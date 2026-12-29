"""The Realtime Trains key also operates with example trains, and the app can say what it read."""
from datetime import datetime

from trainframe import data
from trainframe.data import http, rtt
from trainframe.settings import AppSettings

NOW = datetime(2026, 12, 29, 12, 0)


def test_the_key_is_used_with_example_trains(monkeypatch):
    def answer(label, url, params=None, headers=None, **kwargs):
        if url.endswith("get_access_token"):
            return {"token": "t", "validUntil": "2099-01-01T00:00:00Z"}
        return {"services": [{"scheduleMetadata": {"operator": {"code": "SE"}}}]}

    monkeypatch.setattr(http, "get_json", answer)
    rtt._tokens.clear(), rtt._results.clear(), rtt._reports.clear()
    settings = AppSettings(demo=True, rtt_token="example-key", stations=["KGX"])
    snap = data.get_snapshot(settings, NOW)
    assert snap.error is None
    report = data.rtt_report(settings, snap.stations)
    assert report["special"] == 0 and report["trains"] >= 1
