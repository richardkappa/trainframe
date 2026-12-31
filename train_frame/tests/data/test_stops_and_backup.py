"""The stops of the large train, and the timetable when the live services fail."""
from datetime import datetime

import fixtures as fx
import pytest
from trainframe import data
from trainframe.data import demo, geo, ldbws, rtt, tfl_rail
from trainframe.data.timeutil import to_london
from trainframe.model import Departure, Settings

NOW = datetime(2026, 12, 28, 8, 0)
LEAVE = datetime(2026, 12, 28, 8, 5)


def train(destination="Leeds", ref="rtt:gb-nr:A1:2026-12-28", crs="KGX", op="GR"):
    return Departure(crs, destination, LEAVE, LEAVE, False, op, "", None, None, ref=ref)


def place(name, code, display="CALL", call="ADVERTISED_OPEN", arrive=True, leave="2026-12-28T08:30:00"):
    t = {"displayAs": display, "scheduledCallType": call, "departure": {"scheduleAdvertised": leave}}
    if arrive:
        t["arrival"] = {"scheduleAdvertised": "2026-12-28T08:29:00"}
    return {"location": {"description": name, "shortCodes": [code]}, "temporalData": t}


def route(*more):
    return {"service": {"locations": [
        place("Before", "BEF"), place("London King's Cross", "KGX", leave="2026-12-28T08:05:00"),
        place("Finsbury Park", "FPK", "PASS", None), place("Stevenage", "SVG"), place("Doncaster", "DON", "CANCELLED"),
        place("Depot", "DEP", call="OPERATIONAL_ONLY"), *more]}}


def test_realtime_trains_stops():
    assert rtt.parse_calls(route(place("Leeds", "LDS")), train()) == ["Stevenage", "Leeds"]
    assert rtt.parse_calls(route(place("York", "YRK", "TERMINATES")), train()) == []      # it does not go to Leeds today
    assert rtt.parse_calls(route(place("Leeds", "LDS")), train(crs="STP")) == []
    for bad in (None, {}, {"service": {"locations": [{}]}}):
        assert rtt.parse_calls(bad, train()) == []


def board(*lists, std="08:05"):
    points = [{"callingPoint": [{"locationName": n, "crs": "X", "st": "09:00", "et": et} for n, et in stops]} for stops in lists]
    return {"trainServices": [fx.service(std, "On time", "Leeds", "LDS", subsequentCallingPoints=points)]}


def test_departure_board_stops(net):
    good = [("Stevenage", "On time"), ("York", "Cancelled"), ("Leeds", "On time")]
    d = train(ref="ldbws:LDS")
    assert ldbws.parse_calls(board(good), d) == ["Stevenage", "Leeds"]
    assert ldbws.parse_calls(board(good, good), d) == []            # it divides
    assert ldbws.parse_calls(board(good[:1]), d) == [] and ldbws.parse_calls(board(good, std="08:06"), d) == []
    assert ldbws.parse_calls(None, d) == []
    net.answers["GetDepBoardWithDetails"] = board(good)
    assert data.calling_points(Settings(ldbws_key="SECRET"), d) == ["Stevenage", "Leeds"]
    assert net.calls[-1][1]["filterCrs"] == "LDS" and "SECRET" not in net.calls[-1][0]


def test_no_stops_is_not_an_error(net):
    assert data.calling_points(Settings(rtt_token="T"), train()) == []
    before = len(net.calls)
    assert data.calling_points(Settings(rtt_token="T"), train(ref="")) == [] and len(net.calls) == before


def test_boards_say_how_to_ask_for_the_stops():
    rows = [r.departure for r in ldbws.parse_board(fx.BOARD, "YRK", to_london(NOW))]
    assert rows[0].ref == "ldbws:KGX"
    two = {"trainServices": [fx.service("08:05", "On time", "A", "AAA")]}
    two["trainServices"][0]["destination"].append({"locationName": "B", "crs": "BBB"})
    assert ldbws.parse_board(two, "YRK", to_london(NOW))[0].departure.ref == ""
    assert all(r.departure.ref.startswith("rtt:gb-nr:") for r in rtt.parse_departures(fx.VICTORIA, "VIC"))


def test_example_stops_go_to_the_destination():
    for (_, end), stops in demo.STOPS.items():
        known = {v[0] for v in geo.station_index().values()}
        assert stops[-1] == end and len(set(stops)) == len(stops)
        assert not [s for s in stops if s not in known and s not in ("Edinburgh", "Berwick-upon-Tweed")], stops


# --- the timetable of TfL ---

def journey(end="Leeds", arrive="Leeds", clock="08:20"):
    stops = [{"name": f"{n} Rail Station"} for n in ("Stevenage", arrive)]
    return {"journeys": [{"legs": [{
        "mode": {"id": "national-rail"}, "scheduledDepartureTime": f"2026-12-28T{clock}:00",
        "departurePoint": {"naptanId": "910GKNGX", "commonName": "London King's Cross Rail Station"},
        "arrivalPoint": {"commonName": f"{arrive} Rail Station"}, "path": {"stopPoints": stops},
        "routeOptions": [{"name": "LNER", "directions": [f"{end} Rail Station"]}]}]}]}


@pytest.fixture
def tfl(net):
    net.answers["StopPoint/Search"] = {"matches": [{"id": "910GKNGX", "icsId": "1", "name": "London King's Cross Rail Station"}]}
    net.answers["JourneyResults"] = journey()
    return net


def tfl_calls(net):
    return [c for c in net.calls if "JourneyResults" in c[0]]


def test_the_timetable_is_the_third_source(tfl):
    snap = data.get_snapshot(Settings(demo=False, ldbws_key="K", rtt_token="T", stations=["KGX"], show_special=False), NOW)
    assert any("raildata" in c[0] for c in tfl.calls) and any("rtt.io" in c[0] for c in tfl.calls)
    assert [d.destination for d in snap.departures] == ["Leeds"] and snap.backup == ["KGX"]
    assert snap.departures[0].stops == ["Stevenage", "Leeds"]
    assert snap.error and snap.source == "" and not snap.timetable        # the app must try the live services again


def test_the_timetable_is_not_used_if_a_live_service_answers(tfl):
    tfl.answers["raildata"] = fx.BOARD
    snap = data.get_snapshot(Settings(demo=False, ldbws_key="K", stations=["KGX"], show_special=False), NOW)
    assert snap.departures and not snap.backup and not tfl_calls(tfl)


def test_the_timetable_requests_are_few(tfl):
    settings = Settings(demo=False, ldbws_key="K", stations=["KGX"], show_special=False, timetable_places="A,B,C,D,E,F")
    for _ in range(4):
        data.get_snapshot(settings, NOW)
    assert len(tfl_calls(tfl)) == tfl_rail.BACKUP_PLACES


def test_a_failed_timetable_is_not_asked_again_at_once(net):
    settings = Settings(demo=False, ldbws_key="K", stations=["KGX"], show_special=False)
    snap = data.get_snapshot(settings, NOW)
    first = len([c for c in net.calls if "tfl" in c[0]])
    assert not snap.backup and "Departures" in snap.error and first
    data.get_snapshot(settings, NOW)
    assert len([c for c in net.calls if "tfl" in c[0]]) == first


def test_only_london_stations_ask_tfl(tfl):
    snap = data.get_snapshot(Settings(demo=False, ldbws_key="K", stations=["YRK"], show_special=False), NOW)
    assert not snap.backup and not snap.departures and not [c for c in tfl.calls if "tfl" in c[0]]


def test_a_live_service_that_hangs(tfl, monkeypatch):
    import threading
    stop = threading.Event()
    monkeypatch.setattr(data, "LIVE_SECONDS", .05)
    monkeypatch.setattr(ldbws, "fetch_board", lambda *a: stop.wait(5) and [])
    try:
        snap = data.get_snapshot(Settings(demo=False, ldbws_key="K", stations=["KGX"], show_special=False), NOW)
    finally:
        stop.set()
    assert snap.backup == ["KGX"] and snap.departures


def test_the_timetable_does_not_say_that_there_is_no_train(tfl):
    focus = [{"days": "all", "from": "00:00", "to": "23:59", "stations": {"KGX": ["York", "Leeds"]}}]
    from trainframe.settings import AppSettings
    snap = data.get_snapshot(AppSettings(demo=False, ldbws_key="K", stations=["KGX"], show_special=False, focus_times=focus), NOW)
    assert snap.backup and snap.missing == []


def test_stops_only_if_the_journey_goes_to_the_end():
    rows = tfl_rail.parse_journeys(journey(arrive="York"), "KGX", "910GKNGX", to_london(NOW))
    assert rows[0].departure.destination == "Leeds" and rows[0].departure.stops is None
