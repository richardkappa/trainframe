"""London Trams. The answers have the shape of the real ones; the stops here are Wimbledon and Church Street."""
from datetime import datetime

import pytest
from trainframe import data
from trainframe.data import geo, http, tfl
from trainframe.data.timeutil import to_london
from trainframe.model import Settings

NOW = datetime(2026, 7, 6, 9, 0)            # summer time: TfL sends UTC
WMB, CST = "940GZZCRWMB", "940GZZCRCHR"


def stop(code, name, lat, lon, kind="NaptanMetroStation"):
    return {"naptanId": code, "stopType": kind, "commonName": name, "lat": lat, "lon": lon}


STOPS = [stop("9400ZZCRWMB1", "Wimbledon", 51.42, -0.2, "NaptanMetroPlatform"),
         stop(WMB, "Wimbledon Tram Stop", 51.4214, -0.2064), stop(CST, "Church Street", 51.3737, -0.1037), {"bad": 1}]


def tram(vehicle, minute, end, name):
    return {"vehicleId": vehicle, "modeName": "tram", "destinationNaptanId": end, "destinationName": name,
            "expectedArrival": f"2026-07-06T08:{minute:02}:30Z", "timeToStation": 60}


def live(*stations, **more):
    return Settings(demo=False, stations=list(stations), **more)


@pytest.fixture
def trams(net):
    net.answers.update({"Line/tram/StopPoints": STOPS, "postcodes.io": {"result": {"latitude": 51.4214, "longitude": -0.206}},
                        f"{CST}/Arrivals": [tram("2546", 12, "x", "Elmers End"), tram("2559", 5, WMB, "Wimbledon"),
                                            tram("2559", 5, WMB, "Wimbledon"), tram("9", 20, "x", "New Addington"), None],
                        f"{WMB}/Arrivals": [tram("2560", 7, WMB, "Wimbledon")]})
    return net


def test_trams_need_no_key(trams):
    snap = data.get_snapshot(live(CST), NOW)
    assert snap.error is None and [s.name for s in snap.stations] == ["Church Street Tram Stop"]
    assert [(d.destination, d.scheduled.strftime("%H:%M"), d.train_class, d.arrives) for d in snap.departures] == [
        ("Wimbledon", "09:05", "VARIO", False), ("Elmers End", "09:12", "CR4000", False), ("New Addington", "09:20", None, False)]
    assert not any("rail" in c[0] for c in trams.calls if "tfl" not in c[0] and "routed" not in c[0])


def test_end_of_the_line(trams):
    d, = data.get_snapshot(live(WMB), NOW).departures
    assert d.arrives and d.destination == "Trams that arrive here"      # do not invent where it goes next


def test_tram_stops_are_found_by_postcode_only_near_the_lines(trams):
    assert WMB in [s.crs for s in data.nearby_stations("SW19 7NL", 15)]
    trams.calls.clear()
    trams.answers["postcodes.io"] = {"result": {"latitude": 53.96, "longitude": -1.09}}
    data.nearby_stations("YO24 1AB", 15)
    assert not any("tfl" in c[0] for c in trams.calls)


@pytest.mark.parametrize("severity,reason,bus", [(8, "", True), (3, "Replacement buses are running", True), (10, None, False)])
def test_replacement_buses(trams, severity, reason, bus):
    trams.answers[f"{CST}/Arrivals"] = []
    trams.answers["Line/tram/Status"] = [{"lineStatuses": [{"statusSeverity": severity, "reason": reason}]}]
    snap = data.get_snapshot(live(CST), NOW)
    assert snap.buses == ([CST] if bus else []) and snap.departures == [] and snap.error is None


def test_tfl_failure_keeps_the_other_stations(net):
    snap = data.get_snapshot(live("KGX", CST, ldbws_key="K"), NOW)
    assert [s.crs for s in snap.stations] == ["KGX"] and "Tram stops: no connection" in snap.error
    with pytest.raises(http.DataError):
        tfl.parse_arrivals({}, CST, to_london(NOW))
    assert geo.places(["KGX"]) is geo.station_index()


def test_fleet_numbers():
    assert [tfl.tram_class(n) for n in ("2530", 2553, "2554", 2565, 2566, "", None)] == ["CR4000"] * 2 + ["VARIO"] * 2 + [None] * 3


def test_demo_tram_stop_needs_no_network(net):
    snap = data.get_snapshot(Settings(stations=["KGX", CST]), NOW)
    assert {d.train_class for d in snap.departures if d.station_crs == CST} == {"CR4000", "VARIO"} and net.calls == []
