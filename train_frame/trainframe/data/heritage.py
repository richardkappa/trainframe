"""The bundled list of special trains: specials.json. Each date was read on the page in `source`.

date, end   first and last day          time    departure time; absent if the page does not give it
engine      folder in art/, or null if the page does not name the engine.
            Then `trainframe/specials.py` selects a drawing: an engine of that railway, or a usual steam train
line        a line in LINES that the train can use; no page gives the full route

A train is near home if it starts at a station of the user, or if its line has a station near one of them.
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from ..model import SpecialTrain, Station
from . import geo
from .timeutil import parse_iso

FILE = Path(__file__).with_name("specials.json")


# Stations on the usual line between the places that the source names.
LINES = {
    "london-dover": ("BRX HNH WDU SYH PNE KTH BKJ SRT BMS BKL PET SAY FNR LGF MEP SOR RTR CTM GLM RAI NGT SIT TEY FAV "
                     "SEG CBE DVP").split(),
    "london-hastings": "ECR EBN HGS TBW TON SEV SAY BKL BMS SRT BKJ KTH PNE SYH WDU HNH BRX".split(),    # out and back
    "london-york": "KGX FPK SVG HIT SDY HUN PBO GRA NNG RET DON YRK".split(),
    "london-woking": "SNS WOK".split(),
}
NEAR_METRES = 1500


@lru_cache(maxsize=1)
def entries() -> tuple[dict, ...]:
    return tuple(json.loads(FILE.read_text(encoding="utf-8")))


def _station_on(line: str | None, stations: list[Station]) -> str:
    """Name of the station of this line that is nearest to the user's stations, or ""."""
    index = geo.station_index()
    near = [(geo.distance_m(*index[s.crs][1:], *index[c][1:]), index[c][0])
            for c in LINES.get(line, ()) for s in stations if s.crs in index]
    metres, name = min(near, default=(NEAR_METRES + 1, ""))
    return name if metres <= NEAR_METRES else ""


def specials(stations: list[Station]) -> list[SpecialTrain]:
    result, names = [], {s.name for s in stations}
    for e in entries():
        may_pass = _station_on(e.get("line"), stations)
        starts_here = e["place"].split(" (")[0] in names and not e.get("end")
        sure = starts_here and "time" in e and "check" not in e["place"]
        result.append(SpecialTrain(
            e["title"], parse_iso(f"{e['date']}T{e.get('time', '00:00')}"), e["place"], e["kind"],
            True if may_pass or starts_here else None, e["source"],
            parse_iso(e["end"]) if e.get("end") else None, e.get("engine") or "",
            "" if starts_here else may_pass, sure))
    return result
