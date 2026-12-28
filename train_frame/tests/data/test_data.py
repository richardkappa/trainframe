import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))

import fixtures as fx  # noqa: E402
from trainframe import data  # noqa: E402
from trainframe.data import geo, http, ldbws, rtt  # noqa: E402
from trainframe.data.classes import estimate_class  # noqa: E402
from trainframe.data.timeutil import clock_near, to_london  # noqa: E402
from trainframe.model import Settings  # noqa: E402

real_get_json = http.get_json
NOW = datetime(2026, 12, 28, 8, 0)



def table(net):
    """Answer a routing request in the order of the stations in the URL."""
    def answer(params):
        points = net.calls[-1][0].rsplit("/", 1)[1].split(";")[1:]
        where = {f"{lon:.6f},{lat:.6f}": c for c, (_, lat, lon) in geo.station_index().items()}
        return {"code": "Ok", "durations": [[0] + [fx.SECONDS.get(where[p]) for p in points]]}
    net.answers["routed-foot"] = answer


def live(**more):
    return Settings(demo=False, ldbws_key="SECRET-KEY", **more)


# --- stations and walking ---

def test_station_file():
    index = geo.station_index()
    assert len(index) > 2500
    assert index["STP"][0] == "London St Pancras International" and index["KGX"][0] == "London King's Cross"


def test_routed_walk_drops_the_far_station(net):
    net.answers["postcodes.io"] = fx.POSTCODE
    table(net)
    found = data.nearby_stations("n1 9al", 15)
    assert [(s.crs, s.walk_minutes, s.walk_estimated) for s in found] == [
        ("KGX", 4.0, False), ("STP", 6.5, False)]
    assert [s.crs for s in data.nearby_stations("N1 9AL", 20)][:3] == ["KGX", "STP", "EUS"]


def test_walk_estimate_and_cache(net):
    net.answers["postcodes.io"] = fx.POSTCODE
    found = data.nearby_stations("N1 9AL", 15)   # routing fails
    assert [s.crs for s in found] == ["KGX", "STP", "EUS"] and all(s.walk_estimated for s in found)
    count = len(net.calls)
    data.nearby_stations("N1 9AL", 15)
    assert len(net.calls) == count   # postcode cached, routing not repeated at once


def test_disk_cache(net, monkeypatch):
    net.answers["postcodes.io"] = fx.POSTCODE
    table(net)
    data.nearby_stations("N1 9AL", 15)
    net.answers.clear()
    monkeypatch.setattr(geo, "_memory", None)
    assert not data.nearby_stations("N1 9AL", 15)[0].walk_estimated


def test_bad_postcode(net):
    for bad in ("", "../x", "N1"):
        with pytest.raises(data.DataError):
            data.nearby_stations(bad, 15)
    assert net.calls == []


# --- departures ---

def test_parse_board():
    rows = [r.departure for r in ldbws.parse_board(fx.BOARD, "YRK", to_london(NOW))]
    assert len(rows) == 6
    first, late, cancelled, delayed, _, bus = rows
    assert bus.train_class == "BUS" and bus.destination == "Leeds" and all(d.train_class != "BUS" for d in rows[:5])
    assert first.expected == first.scheduled and first.coaches == 5 and first.train_class == "801"
    assert (late.expected - late.scheduled) == timedelta(minutes=7) and late.train_class is None and late.possible_class == "801"    # 8 coaches: not sure
    assert cancelled.cancelled and cancelled.expected is None and cancelled.coaches is None
    assert not delayed.cancelled and delayed.expected is None and delayed.coaches == 5


def test_midnight_and_summer_time():
    now = to_london(datetime(2026, 12, 28, 23, 50))
    assert clock_near("00:05", now).day == 29
    assert clock_near("23:45", to_london(datetime(2026, 12, 28, 0, 5))).day == 27
    assert clock_near("x", now) is None
    summer = to_london(datetime(2026, 7, 1, 7, 0, tzinfo=timezone.utc))
    assert summer.hour == 8


def test_board_not_understood():
    with pytest.raises(data.DataError):
        ldbws.parse_board({"fault": {}}, "STP", to_london(NOW))


def test_fetch_uses_header_and_next_address(net):
    net.answers["dep1_2"] = http.DataError("Departures: the key was refused (HTTP 401)", 401)
    net.answers["dep/"] = fx.BOARD
    assert ldbws.fetch_board("SECRET", "YRK", to_london(NOW), 500)
    url, params, headers = net.calls[-1]
    assert headers == {"x-apikey": "SECRET"} and "SECRET" not in url and params["timeWindow"] == 120
    ldbws.fetch_board("K", "YRK", to_london(NOW), 40)
    assert "dep/" in net.calls[-1][0] and len(net.calls) == 3   # good address remembered


def test_fetch_falls_back_to_detailed_board(net):
    net.answers["GetDepartureBoard"] = http.DataError("Departures: server error (HTTP 500)", 500)
    net.answers["GetDepBoardWithDetails"] = fx.BOARD
    assert ldbws.fetch_board("K", "YRK", to_london(NOW), 40)


# --- snapshot ---

def ready(net):
    net.answers["postcodes.io"] = fx.POSTCODE
    table(net)
    net.answers["raildata"] = fx.BOARD


def test_snapshot_window(net):
    ready(net)
    snap = data.get_snapshot(live(stations=["YRK"]), NOW)
    assert snap.error is None and not snap.demo
    assert [d.scheduled.strftime("%H:%M") for d in snap.departures] == ["08:05", "08:06", "08:12", "08:14", "08:10"]
    assert snap.departures[0].scheduled.tzinfo is None   # same kind as `now`


def test_snapshot_count(net):
    ready(net)
    snap = data.get_snapshot(live(stations=["YRK"], list_mode="count", per_direction=1), NOW)
    assert [d.destination for d in snap.departures] == ["London Kings Cross", "Edinburgh"]


def test_snapshot_keeps_listed_station_out_of_range(net):
    ready(net)
    snap = data.get_snapshot(live(stations=["STP", "KGX", "EUS"]), NOW)
    assert [(s.crs, s.walk_minutes) for s in snap.stations] == [("KGX", 4.0), ("STP", 6.5), ("EUS", 18.0)]


def test_snapshot_never_raises(net):
    snap = data.get_snapshot(live(), NOW)
    assert "no connection" in snap.error and "SECRET" not in snap.error
    assert "No Live Departure Board key" in data.get_snapshot(Settings(demo=False), NOW).error
    assert data.get_snapshot(Settings(demo=False, window_minutes="x", ldbws_key=None), NOW).error


def test_aware_now(net):
    ready(net)
    snap = data.get_snapshot(live(stations=["YRK"]), NOW.replace(tzinfo=timezone.utc))
    assert snap.departures[0].scheduled.utcoffset() is not None


def test_demo_has_no_network(net):
    for mode in ("window", "count"):
        snap = data.get_snapshot(Settings(list_mode=mode), NOW)
        assert snap.demo and snap.error is None and snap.special.kind == "pullman"
        assert {d.train_class for d in snap.departures} >= {"801", "700"}
    assert any(d.cancelled for d in data.get_snapshot(Settings(), NOW).departures)
    assert net.calls == []


# --- special trains ---

def test_rtt_token_and_filter(net):
    net.answers.update({"get_access_token": fx.TOKEN, "location": lambda p: fx.VICTORIA if p["code"] == "VIC" else None,
                        "/gb-nr/service": fx.ROUTE})
    ready(net)
    snap = data.get_snapshot(live(rtt_token="REFRESH"), NOW)
    s = snap.special
    assert (s.kind, s.near, s.place, s.when) == ("pullman", True, "London King's Cross", datetime(2026, 12, 28, 11, 14, 30))
    rtt_calls = [c for c in net.calls if "rtt.io" in c[0]]
    assert rtt_calls[0][2]["Authorization"] == "Bearer REFRESH"
    assert all(c[2]["Authorization"] == "Bearer short" for c in rtt_calls[1:])
    data.get_snapshot(live(rtt_token="REFRESH"), NOW)
    assert len([c for c in net.calls if "rtt.io" in c[0]]) == len(rtt_calls)   # cached


def test_rtt_unknown_route_is_none_in_simple_mode():
    empty = {"service": {"locations": []}}
    assert rtt.parse_route(empty, {"KGX": "London King's Cross"}, False)[0] is None
    assert rtt.parse_route(empty, {"KGX": "London King's Cross"}, True)[0] is False


def test_rtt_failure_keeps_departures(net):
    ready(net)
    net.answers["rtt.io"] = http.DataError("Special trains: too many requests (HTTP 429)", 429)
    snap = data.get_snapshot(live(rtt_token="T"), NOW)
    assert snap.departures and "429" in snap.error


def test_manual_specials(net):
    ready(net)
    items = [{"title": "Far", "when": "2026-12-29T09:00", "place": "York", "kind": "steam"},
             {"title": "Near", "when": "2026-12-30T09:00", "place": "London King's Cross", "kind": "pullman"},
             {"title": "Old", "when": "2020-01-01T09:00", "place": "London St Pancras International", "kind": "steam"}]
    snap = data.get_snapshot(live(manual_specials=items), NOW)
    assert snap.special.title == "Near" and snap.special.near is True and snap.error is None
    snap = data.get_snapshot(live(manual_specials=[{"title": "x", "when": "soon"}]), NOW)
    assert snap.special is None and "not valid" in snap.error
    assert data.get_snapshot(live(manual_specials=items, show_special=False), NOW).special is None


# --- class estimate and HTTP safety ---

@pytest.mark.parametrize("code,crs,coaches,expected", [
    ("GR", "KGX", 9, "801"), ("LO", "HHY", 5, "378"), ("SN", "BTN", 8, "377"), ("SE", "PET", 8, "465"),
    ("SE", "PET", None, "465"), ("TL", "STP", 8, "700"), ("SE", "PET", 10, "707"), ("LO", "EUS", 5, None),
    ("XX", "KGX", 5, None)])
def test_classes(code, crs, coaches, expected):
    assert estimate_class(code, crs, coaches) == expected


def test_http_error_text_hides_key():
    with pytest.raises(http.DataError) as error:
        real_get_json("Test", "https://127.0.0.1:1/", headers={"x-apikey": "SECRET\nX"})
    assert "SECRET" not in str(error.value) and error.value.__cause__ is None


def test_http_refuses_redirect():
    import threading
    from http.server import BaseHTTPRequestHandler, HTTPServer
    seen = []

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            seen.append(self.path)
            self.send_response(302)
            self.send_header("Location", "/second")
            self.end_headers()

        def log_message(self, *args):
            pass

    server = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    with pytest.raises(http.DataError):
        real_get_json("Test", f"http://127.0.0.1:{server.server_port}/first", headers={"x-apikey": "K"})
    server.shutdown()
    assert seen == ["/first"]
