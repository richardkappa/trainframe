import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from trainframe import data  # noqa: E402
from trainframe.data import geo, http, ldbws, rtt, tfl_rail  # noqa: E402


class FakeNet:
    """Answers by URL part. Unknown URLs fail like a missing network."""

    def __init__(self):
        self.answers, self.calls = {}, []

    def __call__(self, service, url, params=None, headers=None, timeout=10):
        self.calls.append((url, params or {}, headers or {}))
        for part, answer in self.answers.items():
            if part in url:
                answer = answer(params or {}) if callable(answer) else answer
                if isinstance(answer, Exception):
                    raise answer
                return answer
        raise http.DataError(f"{service}: no connection")


@pytest.fixture(autouse=True)
def net(monkeypatch, tmp_path):
    monkeypatch.setenv("TRAINFRAME_CACHE_DIR", str(tmp_path))
    monkeypatch.delenv("TRAINFRAME_LDBWS_URL", raising=False)
    monkeypatch.setattr(geo, "_memory", None)
    monkeypatch.setattr(ldbws, "_good_base", None)
    rtt._tokens.clear()
    rtt._results.clear()
    tfl_rail._backup.clear()
    data._usual.clear()
    fake = FakeNet()
    monkeypatch.setattr(http, "get_json", fake)
    return fake
