"""Postcode, station list and walking times."""
from __future__ import annotations

import csv
import json
import math
import os
import re
import tempfile
import threading
import time
from functools import lru_cache
from pathlib import Path
from urllib.parse import quote

from ..model import Station
from . import http
from .http import DataError

POSTCODES_URL = "https://api.postcodes.io/postcodes/"
ROUTING_URL = "https://routing.openstreetmap.de/routed-foot/table/v1/foot/"
STATIONS_FILE = Path(__file__).with_name("stations_gb.csv")

METRES_PER_MINUTE = 75.0   # 4.5 km/h, the speed that the routing service uses
DETOUR = 1.4               # streets are longer than the straight line
MAX_WALK = 120
MAX_ROUTED = 40            # stations in one routing request
CACHE_SECONDS = 30 * 86400
RETRY_SECONDS = 900        # wait after a routing failure

_lock = threading.RLock()
_memory: dict | None = None
_routing_retry_at = 0.0


@lru_cache(maxsize=1)
def station_index() -> dict[str, tuple[str, float, float]]:
    """CRS code -> (name, lat, lon). Data: ODbL, see stations_gb.LICENCE.txt."""
    with STATIONS_FILE.open(encoding="utf-8", newline="") as handle:
        index = {r["crs"]: (r["name"], float(r["lat"]), float(r["lon"])) for r in csv.DictReader(handle)}
    index["KGX"] = ("London King's Cross", *index["KGX"][1:])      # the file has no apostrophe
    return index


def places(codes=()) -> dict[str, tuple]:
    """station_index and, if a code is a tram stop, the tram stops. Raises DataError if TfL does not answer."""
    from . import tfl
    return {**station_index(), **tfl.stops()} if any(map(tfl.is_tram, codes)) else station_index()


def distance_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    p1, p2 = math.radians(lat1), math.radians(lat2)
    a = (math.sin((p2 - p1) / 2) ** 2
         + math.cos(p1) * math.cos(p2) * math.sin(math.radians(lon2 - lon1) / 2) ** 2)
    return 2 * 6371008.8 * math.asin(math.sqrt(a))


# --- cache on disk -----------------------------------------------------------

def _cache_file() -> Path:
    folder = os.environ.get("TRAINFRAME_CACHE_DIR") or Path.home() / ".cache" / "trainframe"
    return Path(folder) / "geo.json"


def _cache() -> dict:
    global _memory
    if _memory is None:
        try:
            _memory = json.loads(_cache_file().read_text(encoding="utf-8"))
        except (OSError, ValueError, RuntimeError):
            _memory = {}
        if not isinstance(_memory, dict):
            _memory = {}
    return _memory


def _cache_get(key: str):
    with _lock:
        item = _cache().get(key)
    try:
        saved, value = item
        return value if time.time() - saved < CACHE_SECONDS else None
    except (TypeError, ValueError):
        return None


def _cache_put(values: dict) -> None:
    with _lock:
        data = _cache()
        data.update({key: [time.time(), value] for key, value in values.items()})
        try:
            path = _cache_file()
            path.parent.mkdir(parents=True, exist_ok=True)
            handle, name = tempfile.mkstemp(dir=path.parent)  # private file mode
            with os.fdopen(handle, "w", encoding="utf-8") as out:
                json.dump(data, out)
            os.replace(name, path)
        except (OSError, RuntimeError):
            pass  # the memory copy still works


# --- postcode ----------------------------------------------------------------

def normalise_postcode(postcode: str) -> str:
    compact = re.sub(r"\s+", "", str(postcode)).upper()
    if not re.fullmatch(r"[A-Z]{1,2}[0-9][A-Z0-9]?[0-9][A-Z]{2}", compact):
        raise DataError("The postcode is not a full UK postcode")
    return compact


def parse_postcode(payload) -> tuple[float, float]:
    try:
        return float(payload["result"]["latitude"]), float(payload["result"]["longitude"])
    except (KeyError, TypeError, ValueError):
        raise DataError("The postcode has no location") from None


def locate_postcode(postcode: str) -> tuple[float, float]:
    compact = normalise_postcode(postcode)
    cached = _cache_get("pc:" + compact)
    if cached:
        return tuple(cached)
    try:
        payload = http.get_json("Postcode search", POSTCODES_URL + quote(compact))
    except DataError as exc:
        if exc.status == 404:
            raise DataError("The postcode was not found", 404) from None
        raise
    place = parse_postcode(payload)
    _cache_put({"pc:" + compact: list(place)})
    return place


# --- walking time ------------------------------------------------------------

def parse_walk_table(payload, count: int) -> list[float | None]:
    """Minutes from an OSRM table answer. Entry 0 is home itself."""
    try:
        row = payload["durations"][0]
        if payload["code"] != "Ok" or len(row) != count + 1:
            raise ValueError
        return [None if s is None else float(s) / 60 for s in row[1:]]
    except (KeyError, IndexError, TypeError, ValueError):
        raise DataError("Walking route: the answer was not understood") from None


def estimate_walk(home: tuple[float, float], lat: float, lon: float) -> float:
    return distance_m(*home, lat, lon) * DETOUR / METRES_PER_MINUTE


def walk_times(home: tuple[float, float], codes: list[str]) -> dict[str, tuple[float, bool]]:
    """CRS -> (minutes, estimated). Uses one routing request, then the cache."""
    global _routing_retry_at
    index = places(codes)
    base = f"walk:{home[0]:.6f},{home[1]:.6f}:"
    result: dict[str, tuple[float, bool]] = {}
    with _lock:  # one request at a time: the service allows one each second
        for code in codes:
            minutes = _cache_get(base + code)
            if minutes is not None:
                result[code] = (minutes, False)
        missing = [c for c in codes if c not in result][:MAX_ROUTED]
        allowed = os.environ.get("TRAINFRAME_ROUTING", "on").lower() not in ("off", "0", "no")
        if missing and allowed and time.time() >= _routing_retry_at:
            points = [(home[0], home[1])] + [index[c][1:] for c in missing]
            path = ";".join(f"{lon:.6f},{lat:.6f}" for lat, lon in points)
            try:
                times = parse_walk_table(
                    http.get_json("Walking route", ROUTING_URL + path,
                                  {"sources": "0", "annotations": "duration"}), len(missing))
                found = {c: t for c, t in zip(missing, times) if t is not None}
                _cache_put({base + c: t for c, t in found.items()})
                result.update({c: (t, False) for c, t in found.items()})
            except DataError:
                _routing_retry_at = time.time() + RETRY_SECONDS
    for code in codes:
        if code not in result:
            result[code] = (estimate_walk(home, *index[code][1:]), True)
    return result


def make_stations(home: tuple[float, float] | None, codes: list[str]) -> list[Station]:
    """Station objects for known codes, nearest first. No home: walk_minutes is 0.0."""
    index = places(codes)
    walks = walk_times(home, codes) if home else {}
    stations = []
    for code in codes:
        name, lat, lon = index[code]
        minutes, estimated = walks.get(code, (0.0, True))
        stations.append(Station(code, name, lat, lon, round(minutes, 1), estimated))
    return sorted(stations, key=lambda s: s.walk_minutes)


def nearby_stations(postcode: str, walk_minutes: int) -> list[Station]:
    """Stations within the walking time, nearest first.

    Raises DataError (safe text) if the postcode cannot be found.
    """
    limit = max(0.0, min(float(walk_minutes), MAX_WALK))
    home = locate_postcode(postcode)
    reach = limit * METRES_PER_MINUTE
    # A walk is never shorter than the straight line, so this drops no station.
    from . import tfl
    index = station_index()
    if tfl.in_area(*home):
        try:
            index = {**index, **tfl.stops()}
        except DataError:
            pass                    # the railway stations are more important
    close = sorted((d, code) for code, (_, lat, lon) in index.items()
                   if (d := distance_m(*home, lat, lon)) <= reach)
    return [s for s in make_stations(home, [c for _, c in close]) if s.walk_minutes <= limit]
