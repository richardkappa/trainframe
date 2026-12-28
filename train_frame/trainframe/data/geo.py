"""Station list."""
from __future__ import annotations

import csv
import json
import math
import os
import tempfile
import threading
import time
from functools import lru_cache
from pathlib import Path

from ..model import Station

STATIONS_FILE = Path(__file__).with_name("stations_gb.csv")

CACHE_SECONDS = 30 * 86400

_lock = threading.RLock()
_memory: dict | None = None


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
        # An older version kept the location of the home here. Remove it.
        _memory = {k: v for k, v in _memory.items() if not k.startswith(("pc:", "walk:"))}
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


def make_stations(codes: list[str]) -> list[Station]:
    """Station objects for known codes, in the same order."""
    index = places(codes)
    return [Station(code, *index[code][:3]) for code in codes]
