"""National Rail TIMETABLE times from the TfL journey planner. Free, no key. London only.

Used when there is no key, and as the last choice when the live services fail (fetch_backup). These are planned times: they show no delays and no
cancellations. One journey request gives a few trains towards one place; the first leg of each journey is
a real train from the station, with its own final destination.
"""
from __future__ import annotations

import threading
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from datetime import datetime
from urllib.parse import quote

from ..model import Departure, Station
from . import classes, geo, http, tfl
from .http import DataError
from .ldbws import BoardRow
from .timeutil import parse_iso

URL = "https://api.tfl.gov.uk/"
MODES = "national-rail,overground,elizabeth-line"
TIMEOUT = 6
TERMINI = ("London Victoria", "London Bridge", "London Blackfriars", "London Waterloo", "London Charing Cross",
           "London Cannon Street", "London St Pancras", "London King's Cross", "London Euston",
           "London Paddington", "London Liverpool Street")
MAIN_TERMINI = ("London Victoria", "London Bridge")
OPERATORS = {"southeastern": "SE", "southern": "SN", "thameslink": "TL", "london overground": "LO",
             "windrush": "LO", "elizabeth line": "XR", "south western railway": "SW", "great northern": "GN",
             "great western railway": "GW", "greater anglia": "LE", "c2c": "CC", "chiltern railways": "CH",
             "gatwick express": "GX", "lner": "GR", "avanti west coast": "VT", "heathrow express": "HX",
             "east midlands railway": "EM", "hull trains": "HT", "grand central": "GC", "lumo": "LD",
             "london northwestern railway": "LM", "west midlands trains": "LM", "crosscountry": "XC"}


def _short(name: str) -> str:
    return (str(name or "").removesuffix(" Rail Station").removesuffix(" Tram Stop").removesuffix(" Station")
            .split(" (")[0].strip())


def station_ids(name: str) -> tuple[str, str]:
    """(TfL stop id, journey planner id) of a station, kept for 30 days."""
    key = "tfl-rail-" + name.lower()
    known = geo._cache_get(key)
    if known is None:
        answer = http.get_json("TfL stations", f"{URL}StopPoint/Search/{quote(name)}",
                               {"modes": MODES}, timeout=TIMEOUT)
        try:
            found = answer["matches"]
            best = next((m for m in found if _short(m["name"]).lower() == name.lower()), found[0])
            known = [str(best["id"]), str(best.get("icsId") or best["id"])]
        except (AttributeError, IndexError, KeyError, StopIteration, TypeError):
            raise DataError(f"TfL does not know the station {name}") from None
        geo._cache_put({key: known})
    return known[0], known[1]


def _stops(leg: dict, end: str) -> list[str] | None:
    """The stops of a leg, if the journey goes to the last stop of the train. If not, the other stops are not known."""
    try:
        names = [_short(p["name"]) for p in leg["path"]["stopPoints"]]
    except (AttributeError, KeyError, TypeError):
        return None
    if names and names[0] == _short(leg["departurePoint"].get("commonName")):
        names = names[1:]
    return names if names and names[-1] == end and all(names) else None


def parse_journeys(payload, code: str, stop_id: str, now: datetime, name: str = "",
                   modes: str = MODES) -> list[BoardRow]:
    rows = []
    for journey in (payload or {}).get("journeys", []) if isinstance(payload, dict) else []:
        try:
            leg = next(x for x in journey["legs"] if x["mode"]["id"] != "walking")
            start = leg["departurePoint"]
            here = start.get("naptanId") == stop_id or (
                name and _short(start.get("commonName")).lower() == _short(name).lower())
            if not here or leg["mode"]["id"] not in modes.split(","):
                continue
            when = parse_iso(leg.get("scheduledDepartureTime") or leg["departureTime"])
            option = leg["routeOptions"][0]
            operator = str(option["name"])
            end = _short((option.get("directions") or [leg["arrivalPoint"]["commonName"]])[0])
            if when is None or not end:
                continue
            op = OPERATORS.get(operator.lower(), "")
            if leg["mode"]["id"] == "overground":
                op = "LO"
            elif leg["mode"]["id"] == "elizabeth-line":
                op = "XR"
            when = when.astimezone(now.tzinfo).replace(second=0, microsecond=0)
            sure, possible = classes.find(op, code, None, end, f"{when:%H:%M}")
            rows.append(BoardRow(Departure(code, end, when, when, False, op, operator, None, sure, False, possible,
                                           stops=_stops(leg, end)), ""))
        except (AttributeError, IndexError, KeyError, StopIteration, TypeError, ValueError):
            continue
    return rows


def _ask(start: str, places: list, code: str, stop_id: str, now: datetime, name: str,
         modes: str, target) -> list[BoardRow]:
    """One journey request for each place, side by side. `target`: place -> journey planner id."""
    def ask(place: str):
        try:
            return parse_journeys(http.get_json(
                "TfL timetable", f"{URL}Journey/JourneyResults/{quote(start)}/to/{quote(target(place))}",
                {"mode": modes, "date": f"{now:%Y%m%d}", "time": f"{now:%H%M}"}, timeout=TIMEOUT),
                code, stop_id, now, name, modes)
        except DataError as exc:
            return exc

    with ThreadPoolExecutor(max_workers=8) as pool:
        answers = list(pool.map(ask, places))
    good = [a for a in answers if not isinstance(a, DataError)]
    if answers and not good:
        raise answers[0]
    unique = {(r.departure.scheduled, r.departure.destination): r for a in good for r in a}
    return list(unique.values())


def fetch(station: Station, now: datetime, also: tuple[str, ...] = (), most: int = 20) -> list[BoardRow]:
    """Trains from this station in the next hour or so. `also`: more places to ask about. `most`: the limit of places."""
    stop_id, own = station_ids(station.name)
    # TfL allows about 50 requests in a minute with no key, so ask few places.
    wanted = [*also, *MAIN_TERMINI] if also else TERMINI
    places = [p for p in dict.fromkeys(wanted) if p.lower() != station.name.lower()][:most]
    # A hub (rail and other transport together) is not a stop: the planner starts from its number.
    start = own if stop_id.startswith("HUB") else stop_id
    return _ask(start, places, station.crs, stop_id, now, station.name, MODES, lambda p: station_ids(p)[1])


BACKUP_PLACES = 3               # requests for each station, so that 6 stations stay below 50 in a minute
BACKUP_SECONDS = 10 * 60        # keep an answer this long, also "no connection"
BACKUP_KM = 40                  # TfL knows the trains of London
_backup: dict[str, tuple[float, object]] = {}
_backup_lock = threading.Lock()


def in_london(station: Station) -> bool:
    return geo.distance_m(51.5074, -0.1278, station.lat, station.lon) < BACKUP_KM * 1000


def fetch_backup(station: Station, now: datetime, places: tuple[str, ...]) -> list[BoardRow]:
    """Planned times when the live services fail. `places`: ask about the trains to these stations, the best first."""
    with _backup_lock:
        saved = _backup.get(station.crs)
    if saved and saved[0] > time.monotonic():
        value = saved[1]
    else:
        try:
            value = fetch(station, now, places, BACKUP_PLACES)
        except DataError as exc:
            value = exc
        with _backup_lock:
            _backup[station.crs] = (time.monotonic() + BACKUP_SECONDS, value)
    if isinstance(value, DataError):
        raise value
    return [BoardRow(replace(r.departure), r.destination_crs) for r in value]


TRAM_ENDS = ("Wimbledon", "West Croydon", "New Addington")


def fetch_trams(station: Station, now: datetime) -> list[BoardRow]:
    """Trams that START here, from the timetable. Live arrivals do not show them at the end of a line."""
    codes = {_short(v[0]).lower(): k for k, v in tfl.stops().items()}
    places = [p for p in TRAM_ENDS if codes.get(p.lower(), station.crs) != station.crs]
    rows = _ask(station.crs, places, station.crs, station.crs, now, "", "tram", lambda p: codes[p.lower()])
    return [BoardRow(Departure(station.crs, r.departure.destination, r.departure.scheduled,
                               r.departure.expected, False, tfl.OPERATOR, tfl.NAME, None, None), "")
            for r in rows]
