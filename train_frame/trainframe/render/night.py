"""The night picture: three trains, selected at random for each night."""
from __future__ import annotations

import hashlib
import json
import random
from dataclasses import asdict, dataclass
from datetime import datetime

from . import art

@dataclass
class Night:
    trains: list[tuple[str, str]]       # (folder in art/, name), from top to bottom
    battery: int | None = None
    battery_low: bool = False
    frame_margin: int = 100
    stations: tuple[str, ...] = ()      # one for each train; "" if not known

    def fingerprint(self) -> str:
        d = asdict(self)
        d.pop("battery")
        return hashlib.sha256(json.dumps(d, sort_keys=True).encode()).hexdigest()[:24]


def build_night(evening: datetime, battery: int | None = None, frame_margin: int = 100,
                local: dict[str, str] | None = None) -> Night:
    """The same `evening` date always gives the same trains.

    local: {folder in art/: name of a station near home where this train calls}. It comes before the large station.
    """
    folders = [f for f in art.all_trains() if not f.startswith("bus-")]
    chosen = random.Random(f"night|{evening:%Y-%m-%d}").sample(folders, min(3, len(folders)))
    return Night([(f, art.folder_name(f)) for f in chosen], battery, battery is not None and 0 < battery < 20, frame_margin,
                 tuple((local or {}).get(f) or art.station(f) for f in chosen))
