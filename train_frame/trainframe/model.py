from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime

@dataclass
class Station:
    crs: str
    name: str
    lat: float
    lon: float

@dataclass
class Departure:
    station_crs: str
    destination: str
    scheduled: datetime
    expected: datetime | None
    cancelled: bool
    operator_code: str      # ATOC code: LO, SN, SE, TL
    operator: str
    coaches: int | None
    train_class: str | None  # "378", "801"...; an estimate. Also "BUS" (replaces a train), "CR4000", "VARIO" (trams)
    arrives: bool = False    # a tram that ends here; where it goes next is not known
    possible_class: str | None = None   # only for the picture, if train_class is None: do not show its name or facts
    ref: str = ""            # how to ask for its stops: "rtt:<identity>" or "ldbws:<code of the last station>"; "" = not possible
    stops: list[str] | None = None      # stations after this one, to the destination. None: not known (yet)

@dataclass
class SpecialTrain:
    title: str
    when: datetime
    place: str
    kind: str               # "steam", "pullman", "other"
    near: bool | None       # None if route not checked
    source: str
    end: datetime | None = None     # last day, if it runs on more than one day
    engine: str = ""        # folder in art/ of the engine; "" if it is not known
    may_pass: str = ""      # a station near home that it can pass; the time there is not known
    time_known: bool = False    # True if `when` is the time at a station near home
    about: str = ""         # words below the picture: which engine, and how sure that is
    watched: bool = False   # it uses a station that the user watches for special trains only

@dataclass
class Snapshot:
    generated: datetime
    stations: list[Station] = field(default_factory=list)
    departures: list[Departure] = field(default_factory=list)
    special: SpecialTrain | None = None     # the next one
    specials: list[SpecialTrain] = field(default_factory=list)  # all of them
    # focus times: (station code, place, True if there is no train for the rest of today)
    missing: list[tuple[str, str, bool]] = field(default_factory=list)
    buses: list[str] = field(default_factory=list)   # stations where buses replace trains, with no times
    error: str | None = None
    demo: bool = False
    timetable: bool = False     # planned times only (TfL): no delays, no cancellations
    backup: list[str] = field(default_factory=list)     # stations with planned times (TfL), because the live services failed
    source: str = ""            # where the train times come from: "rtt" = Realtime Trains
    places: list[tuple[str, str]] = field(default_factory=list)   # (station code, destination) of all the rows that were read

@dataclass
class Settings:
    stations: list[str] = field(default_factory=lambda: ["KGX", "STP"])
    interval_minutes: int = 15
    start_hour: int = 6
    end_hour: int = 21
    list_mode: str = "window"     # "window" or "count"
    window_minutes: int = 40
    per_direction: int = 2
    show_list: bool = True
    show_special: bool = True
    big_picture: str = "next"     # "next", "rotate" or "fact" (a train and a fact about it)
    travel_minutes: dict[str, int] = field(default_factory=dict)     # station code -> minutes from home to it
    style: str = "orange_side"
    demo: bool = True
    ldbws_key: str = ""
    rtt_token: str = ""
    timetable_places: str = ""   # no key: TfL timetable times towards the London termini and these stations
    special_stations: list[str] = field(default_factory=lambda: ["VIC", "LBG"])      # watched for special trains only
    manual_specials: list[dict] = field(default_factory=list)  # {title, when ISO, place, kind}
