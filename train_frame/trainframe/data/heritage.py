"""The bundled list of special trains: specials.json. Each date was read on the page in `source`.

date, end   first and last day          time    departure time; absent if the page does not give it
engine      folder in art/, or null if the page does not name the engine.
            Then `trainframe/specials.py` selects a drawing: an engine of that railway, or a usual steam train
about       words below the picture: which engine, and how sure that is
line        a line in LINES that the train can use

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


# Stations on the line of each train. Routes of 2027 are not published in full, except where the page of the operator
# names the places. The other parts are from logs of the same trains in 2024 to 2026: see docs/SPECIALS.md, "Routes".
_OUT_WEST = "CLJ BNS BNI KWB BFD HOU FEL SNS VIR CHY ASN BFN WOK WNF BSK"
LINES = {
    # out by Denmark Hill and Chatham, back by Folkestone, Tonbridge and Herne Hill; some trains use Herne Hill both ways
    "london-dover": ("BRX DMK NHD CTF BGM RVB SRT BMS BKL SMY SAY FNR LGF MEP SOR RTR CTM GLM RAI NGT SIT TEY FAV SEG CBE "
                     "DVP FKC AFK HCN PDW TON SEV ORP PET BKJ KTH PNE SYH WDU HNH").split(),
    # out by Crystal Palace and Lewes, back by Tunbridge Wells, Catford and Denmark Hill
    "london-hastings": ("BRX HNH TUH WNW GIP CYP NWD ECR PUR RDH GTW TBD HHE WVF CBR LWS PLG EBN PEV BEX HGS CWU BAT RBR "
                        "WAD TBW TON SEV BBL OTF SAY SMY BKL BMS SRT RVB BGM CTF NHD DMK").split(),
    "london-york": "KGX FPK SVG HIT SDY HUN PBO SPA SLR LCN DON YRK".split(),       # not by Grantham
    "london-woking": _OUT_WEST.split(),                                             # and the same way back
    "london-weymouth": f"{_OUT_WEST} WEY WAL SUR WIM".split(),                      # back to Waterloo
    "london-exeter": "CLJ WIM SUR WEY WOK BSK SAL TMC AXM HON EXD TAU BRI BTH WSB".split(),
    "london-minehead": "EAL SLO MAI RDG NBY PEW WSB TAU".split(),
    # only the stops
    "tonbridge-kensington": "TON SEV ORP BMS KPA".split(),
    "london-crewe": "WFJ MKC RUG NUN CRE".split(),                                  # blue electric engine
    "london-york-fast": "SVG HUN PBO YRK".split(),                                  # electric engine
    "suffolk-stratford": "BSE IPS COL WTM SRA".split(),
    "shoeburyness-stratford": "SRY SOC LES BKG SRA".split(),
    "epsom-chichester": "EPS DKG HRH PUL ARU BAA CCH".split(),
    "wycombe-oxford": "HWY PRR HDM BIT OXP OXF".split(),
    "northampton-reading": "NMP MKC LBZ HML WFJ SLO MAI RDG HGD".split(),
    "milton-keynes-newbury": "MKC LBZ HML WFJ SLO MAI RDG NBY".split(),
    "bedford-reading": "BDM LUT SAC SLO MAI RDG NBY HGD PEW".split(),
    "woking-salisbury": "WOK GLD HSL PTR HAV CSA FRM ESL SAL".split(),
    "three-bridges-chichester": "TBD HHE BUG HOV WRH BAA CCH".split(),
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
            "" if starts_here else may_pass, sure, e.get("about", "")))
    return result
