from datetime import datetime
from zoneinfo import ZoneInfo

from trainframe.data import tfl_rail


def test_parse_first_leg_only():
    leg = {"mode": {"id": "national-rail"}, "departurePoint": {"naptanId": "910GXXXXXXX"},
           "arrivalPoint": {"commonName": "A Rail Station"}, "scheduledDepartureTime": "2027-01-01T09:14:00",
           "routeOptions": [{"name": "Southeastern", "directions": ["London Victoria Rail Station"]}]}
    payload = {"journeys": [{"legs": [leg]}, {"legs": [{**leg, "departurePoint": {"naptanId": "other"}}]}, {}]}
    rows = tfl_rail.parse_journeys(payload, "XXX", "910GXXXXXXX", datetime(2027, 1, 1, 9))
    assert [(r.departure.destination, r.departure.operator_code, r.departure.scheduled.minute) for r in rows] == [
        ("London Victoria", "SE", 14)]
    assert tfl_rail.parse_journeys(None, "XXX", "910GXXXXXXX", datetime(2027, 1, 1, 9)) == []


def test_a_hub_station_is_matched_by_name_and_tram_names_are_short():
    leg = {"mode": {"id": "overground"}, "departureTime": "2026-12-27T18:00:00",
           "departurePoint": {"naptanId": "910GXXXX", "commonName": "Example Rail Station"},
           "routeOptions": [{"name": "Windrush", "directions": ["West Croydon Rail Station"]}]}
    now = datetime(2026, 12, 27, 17, 55, tzinfo=ZoneInfo("Europe/London"))
    rows = tfl_rail.parse_journeys({"journeys": [{"legs": [leg]}]}, "EXA", "HUBEXA", now, "Example")
    assert [(r.departure.destination, r.departure.operator_code) for r in rows] == [("West Croydon", "LO")]
    assert tfl_rail._short("Wimbledon Tram Stop") == "Wimbledon"
