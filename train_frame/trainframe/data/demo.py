"""Sample data. Uses no network. The times are invented."""
from __future__ import annotations

from datetime import datetime, timedelta

from ..model import Departure, Settings, SpecialTrain, Station
from . import geo, tfl
from .classes import CHATHAM_METRO, WINDRUSH, estimate_class
from .ldbws import BoardRow


NAMES = {"LO": "London Overground", "SN": "Southern", "SE": "Southeastern", "TL": "Thameslink", "GR": "LNER", "TRAM": tfl.NAME}

# (first minute, repeat, operator, destination, CRS, coaches, minutes late or None=cancelled)
KINGS_CROSS = [(5, 30, "GR", "Edinburgh", "EDB", 9, 0),
               (9, 30, "GR", "Leeds", "LDS", 9, 6),
               (18, 30, "GR", "York", "YRK", 9, 0),
               (27, 60, "GR", "Newcastle", "NCL", 9, None)]
ST_PANCRAS = [(7, 15, "TL", "Brighton", "BTN", 12, 0),
              (12, 15, "TL", "Bedford", "BDM", 12, 0),
              (16, 30, "TL", "Cambridge", "CBG", 8, 3)]
WINDRUSH_LINE = [(4, 15, "LO", "Highbury & Islington", "HHY", 5, 0),
                 (13, 15, "LO", "West Croydon", "WCY", 5, 0),
                 (11, 30, "LO", "Crystal Palace", "CYP", 5, 4)]
METRO_LINE = [(6, 15, "SE", "London Victoria", "VIC", 8, 0),
              (9, 15, "SE", "Orpington", "ORP", 8, 2)]
TRAMS = [(6, 10, "TRAM", "Wimbledon", "", None, 0), (11, 15, "TRAM", "West Croydon", "", None, 0),
         (14, 20, "TRAM", "New Addington", "", None, 0)]
OTHER = [(5, 20, "SN", "London Victoria", "VIC", 8, 0), (12, 20, "SN", "Brighton", "BTN", 8, 0)]


# Real stations on the real lines, in the correct order. A train that leaves from a different station has no stops here.
STOPS = {("KGX", "Edinburgh"): ["York", "Darlington", "Newcastle", "Berwick-upon-Tweed", "Edinburgh"],
         ("KGX", "Leeds"): ["Peterborough", "Doncaster", "Wakefield Westgate", "Leeds"],
         ("KGX", "York"): ["Stevenage", "Peterborough", "Grantham", "Newark Northgate", "Doncaster", "York"],
         ("KGX", "Newcastle"): ["Peterborough", "York", "Darlington", "Durham", "Newcastle"],
         ("STP", "Brighton"): ["Farringdon", "City Thameslink", "London Blackfriars", "London Bridge", "East Croydon",
                               "Gatwick Airport", "Three Bridges", "Haywards Heath", "Burgess Hill", "Brighton"],
         ("STP", "Bedford"): ["St Albans", "Harpenden", "Luton Airport Parkway", "Luton", "Flitwick", "Bedford"],
         ("STP", "Cambridge"): ["Finsbury Park", "Stevenage", "Hitchin", "Letchworth Garden City", "Royston", "Cambridge"]}


def pattern(crs: str) -> list[tuple]:
    if crs in ("KGX", "STP"):
        return KINGS_CROSS if crs == "KGX" else ST_PANCRAS
    if tfl.is_tram(crs):
        return TRAMS
    return WINDRUSH_LINE if crs in WINDRUSH else METRO_LINE if crs in CHATHAM_METRO else OTHER


def stations(settings: Settings) -> list[Station]:
    index = {**{c: ("Tram stop", 0.0, 0.0) for c in settings.stations if tfl.is_tram(str(c))},
             **geo.station_index(), **tfl.stops(network=False)}
    codes = [c for c in dict.fromkeys(str(c).strip().upper() for c in settings.stations) if c in index]
    codes = codes or ["KGX", "STP"]
    result = [Station(c, *index[c][:3]) for c in codes]
    return result


def rows(chosen: list[Station], now: datetime, minutes: int, places: tuple[str, ...] = ()) -> list[BoardRow]:
    """`places`: if given, the example trains (not the trams) go to these stations."""
    start = now.replace(second=0, microsecond=0)
    result = []
    for station in chosen:
        for number, (first, repeat, code, name, crs, coaches, late) in enumerate(pattern(station.crs)):
            if places and code != "TRAM":
                name, crs = places[number % len(places)], ""
            for offset in range(first, minutes + 1, repeat):
                scheduled = start + timedelta(minutes=offset)
                result.append(BoardRow(Departure(
                    station.crs, name, scheduled,
                    None if late is None else scheduled + timedelta(minutes=late),
                    late is None, code, NAMES[code], coaches,
                    ("CR4000", "VARIO")[offset % 2] if code == "TRAM"
                    else estimate_class(code, station.crs, coaches), stops=STOPS.get((station.crs, name))), crs))
    return result


def special(now: datetime, place: str) -> SpecialTrain:
    when = (now + timedelta(days=1)).replace(hour=11, minute=5, second=0, microsecond=0)
    return SpecialTrain("Sample Pullman train", when, place, "pullman", True, "Sample")
