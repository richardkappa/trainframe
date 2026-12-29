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


def test_a_watched_station_is_only_for_special_trains(monkeypatch):
    asked = []

    def answer(label, url, params=None, headers=None, **kwargs):
        if url.endswith("get_access_token"):
            return {"token": "t", "validUntil": "2099-01-01T00:00:00Z"}
        if url.endswith("/gb-nr/service"):
            return {"service": {"locations": []}}
        asked.append(params["code"])
        operator = "WR" if params["code"] == "VIC" else "SE"
        return {"services": [{"scheduleMetadata": {"operator": {"code": operator}, "inPassengerService": True,
                                                   "uniqueIdentity": "gb-nr:X:1"},
                              "temporalData": {"departure": {"scheduleAdvertised": "2026-12-29T18:00:00"}}}]}

    monkeypatch.setattr(http, "get_json", answer)
    rtt._tokens.clear(), rtt._results.clear(), rtt._reports.clear()
    settings = AppSettings(demo=True, rtt_token="example-key", stations=["KGX"], special_stations=["VIC"],
                           builtin_specials=False)
    snap = data.get_snapshot(settings, NOW)
    assert asked == ["KGX", "VIC"]
    assert [s.crs for s in snap.stations] == ["KGX"]
    assert snap.special.watched and not snap.special.near and snap.special.place == "London Victoria"


def _location(now_text):
    def service(mode="TRAIN", call="ADVERTISED_OPEN", end="London Victoria", code="VIC", **leave):
        return {"scheduleMetadata": {"operator": {"code": "SN", "name": "Southern"}, "modeType": mode,
                                     "inPassengerService": True},
                "temporalData": {"scheduledCallType": call,
                                 "departure": {"scheduleAdvertised": now_text, **leave}},
                "destination": [{"location": {"description": end, "shortCodes": [code]}}]}
    return {"query": {}, "services": [
        service(realtimeForecast="2026-12-29T12:14:00+00:00"), service(end="Late", isCancelled=True),
        service(end="No boarding", call="ADVERTISED_SET_DOWN"), service(end="By road", mode="REPLACEMENT_BUS")]}


def test_the_key_gives_train_times(monkeypatch):
    def answer(label, url, params=None, headers=None, **kwargs):
        if url.endswith("get_access_token"):
            return {"token": "t", "validUntil": "2099-01-01T00:00:00Z"}
        return _location("2026-12-29T12:10:00+00:00")

    monkeypatch.setattr(http, "get_json", answer)
    for store in (rtt._tokens, rtt._results, rtt._reports, rtt._boards, rtt._sent):
        store.clear()
    settings = AppSettings(demo=False, rtt_token="example-key", stations=["KGX"], special_stations=[],
                           show_special=False)
    snap = data.get_snapshot(settings, NOW)
    assert snap.error is None and snap.source == "rtt" and not snap.timetable
    found = {d.destination: d for d in snap.departures}
    assert set(found) == {"London Victoria", "Late", "By road"}
    assert found["London Victoria"].expected == datetime(2026, 12, 29, 12, 14)
    assert found["Late"].cancelled and found["By road"].train_class == "BUS"


def test_the_requests_of_one_minute_stay_below_the_limit(monkeypatch):
    sent = []
    monkeypatch.setattr(http, "get_json", lambda *a, **k: sent.append(1) or {})
    rtt._sent.clear()
    for _ in range(rtt.MAX_REQUESTS):
        rtt._request("Departures", "https://data.rtt.io/x", None, "t")
    try:
        rtt._request("Departures", "https://data.rtt.io/x", None, "t")
    except http.DataError as exc:
        assert exc.status == 429
    else:
        raise AssertionError("the limit did not stop the request")
    assert len(sent) == rtt.MAX_REQUESTS
    rtt._sent.clear()


def test_the_example_trains_go_to_the_written_stations():
    settings = AppSettings(demo=True, stations=["KGX"], timetable_places="Alpha, Beta", show_special=False)
    snap = data.get_snapshot(settings, NOW)
    assert snap.departures and {d.destination for d in snap.departures} <= {"Alpha", "Beta"}
