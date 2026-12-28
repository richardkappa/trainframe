"""London Trams from the TfL Unified API. It is free and needs no key.

The shapes of the answers were read on the live pages Line/tram/StopPoints, Line/tram/Arrivals and
Line/tram/Status. At the end of a line, the arrivals name the stop itself as the destination: TfL does
not say where that tram goes next.
"""
from __future__ import annotations

from datetime import datetime

from ..model import Departure, Station
from . import geo, http
from .http import DataError
from .ldbws import BoardRow
from .timeutil import parse_iso

URL = "https://api.tfl.gov.uk/"
PREFIX = "940GZZCR"                         # all London tram stops
AREA = (51.30, 51.46, -0.25, 0.03)          # the tram lines, with space for a walk: do not ask TfL for other homes
OPERATOR, NAME = "TRAM", "London Trams"


def is_tram(code: str) -> bool:
    return code.startswith(PREFIX)


def in_area(lat: float, lon: float) -> bool:
    return AREA[0] <= lat <= AREA[1] and AREA[2] <= lon <= AREA[3]


def parse_stops(payload) -> dict[str, list]:
    """Stop code -> [name, lat, lon]."""
    stops = {}
    for s in payload if isinstance(payload, list) else []:
        try:
            if s["stopType"] == "NaptanMetroStation" and is_tram(s["naptanId"]):
                stops[s["naptanId"]] = [s["commonName"].strip().lower().endswith("tram stop") and s["commonName"].strip()
                                        or s["commonName"].strip() + " Tram Stop", float(s["lat"]), float(s["lon"])]
        except (AttributeError, KeyError, TypeError, ValueError):
            continue
    if not stops:
        raise DataError("Tram stops: the answer was not understood")
    return stops


def stops(network: bool = True) -> dict[str, list]:
    """All tram stops, kept for 30 days. Raises DataError if they are not known."""
    known = geo._cache_get("tram-stops")
    if known is None:
        if not network:
            return {}
        known = parse_stops(http.get_json("Tram stops", URL + "Line/tram/StopPoints"))
        geo._cache_put({"tram-stops": known})
    return known


def tram_class(vehicle) -> str | None:
    """Fleet numbers: 2530 to 2553 are CR4000 trams, 2554 to 2565 are Variobahn trams."""
    try:
        n = int(vehicle)
    except (TypeError, ValueError):
        return None
    return "CR4000" if 2530 <= n <= 2553 else "VARIO" if 2554 <= n <= 2565 else None


def parse_arrivals(payload, code: str, now: datetime) -> list[BoardRow]:
    if not isinstance(payload, list):
        raise DataError("Trams: the answer was not understood")
    rows, seen = [], set()
    for a in payload:
        try:
            when = parse_iso(a["expectedArrival"])
            if when is None or a.get("modeName", "tram") != "tram" or (a.get("vehicleId"), when) in seen:
                continue
            seen.add((a.get("vehicleId"), when))
            end = str(a.get("destinationNaptanId") or "")
            name = str(a.get("destinationName") or a.get("towards") or "").removesuffix(" Tram Stop")
            arrives = end == code or not name
            when = when.astimezone(now.tzinfo).replace(second=0, microsecond=0)
            rows.append(BoardRow(Departure(code, "Trams that arrive here" if arrives else name, when, when, False,
                                           OPERATOR, NAME, None, tram_class(a.get("vehicleId")), arrives), end))
        except (AttributeError, KeyError, TypeError, ValueError):
            continue
    return rows


def parse_status(payload) -> bool:
    """True if buses replace trams now."""
    try:
        states = [s for line in payload for s in line["lineStatuses"]]
        return any(s.get("statusSeverity") == 8 or "replacement bus" in str(s.get("reason") or "").lower() for s in states)
    except (AttributeError, KeyError, TypeError):
        return False


def fetch(station: Station, now: datetime) -> tuple[list[BoardRow], bool]:
    """(trams, buses replace them)."""
    rows = parse_arrivals(http.get_json("Trams", f"{URL}StopPoint/{station.crs}/Arrivals"), station.crs, now)
    if rows:
        return rows, False
    return [], parse_status(http.get_json("Trams", URL + "Line/tram/Status"))
