"""What a picture must show, without any drawing. Styles turn a Scene into SVG."""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path
import hashlib
import json
import random
from dataclasses import asdict, dataclass, field, replace
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from ..categories import category
from .. import lines
from ..lines import TRAIN_LINES, heading, line_for
from ..model import Departure, Settings, Snapshot
from ..schedule import slot_number, slot_start
from ..settings import LAYOUTS
from ..specials import choose, picture, place_facts
from .. import artdata, focus
from ..data import classes
from . import art as artwork
from .art import drawing, PLAIN, drawings, fact_kind, key_for, known_classes, name_and_fact

LONDON = ZoneInfo("Europe/London")

MAX_STATIONS = 6        # trains from these stations can be in the picture

TUBE = {"BAKERLOO", "CENTRAL", "CIRCLE", "DISTRICT", "JUBILEE", "METROPOLITAN", "NORTHERN", "PICCADILLY",
        "VICTORIA", "WATERLOO-CITY"}
# names that people use for a train, when its title does not have it
NICKNAMES = {"freight-class66": "The Shed", "class43-scotrail": "InterCity 125", "class222-emr": "Meridian"}

# Trains that do not belong to one railway, or with no label in trains.json: the line to show in a train card.
LINES = {**dict.fromkeys(("britannia", "british-pullman", "clan-line", "clun-castle", "flying-scotsman", "tornado"), "Main line tours"),
         "deltic-tulyar": "East Coast Main Line", "class86-electric": "West Coast Main Line",
         "watercress-41312": "Watercress Line"}

def local(t: datetime | None) -> datetime | None:
    """London wall-clock time without a zone. A time without a zone is London time."""
    if t is None or t.tzinfo is None:
        return t
    return t.astimezone(LONDON).replace(tzinfo=None)


def class_key(train_class: str | None) -> str | None:
    """'375/376' -> '375', 'Class 465' -> '465'. Trams and buses have a word: 'CR4000', 'BUS'."""
    if train_class in known_classes():
        return train_class
    digits = "".join(c if c.isdigit() else " " for c in train_class or "").split()
    return digits[0] if digits else None


def class_name(key: str) -> str:
    return f"Class {key}" if key.isdigit() and len(key) == 3 else f"{key} Stock" if key.isdigit() else key


def art_for(d: Departure) -> str:
    return key_for(class_key(d.train_class or d.possible_class), d.operator_code)


EXAMPLE_NOTE = "EXAMPLE TIMES ONLY - not for travel"
# The live services failed, and TfL gave the planned times. Never call them live.
BACKUP_NOTE = "TIMETABLE ONLY, not live - TfL Open Data"
PART_NOTE = "Some times are not live"        # the timetable is for some of the stations only


@dataclass
class Time:
    text: str
    late: bool = False
    cancelled: bool = False

    @property
    def word(self) -> str:
        """A colour alone is not clear for each person: the picture also says it in words."""
        return "cancelled" if self.cancelled else "late" if self.late else ""


@dataclass
class Row:
    destination: str
    art: str
    times: list[Time] = field(default_factory=list)


@dataclass
class Group:
    station: str
    rows: list[Row] = field(default_factory=list)
    lines: int = 0      # focus time: the lines that the station has without it; the times go on into them


@dataclass
class Special:
    title: str
    detail: str
    art: str
    near: bool
    label: str = "SPECIAL TRAIN"
    place: str = ""         # as in the list of special trains
    fact: str = ""          # about the line where the train runs; box layouts only
    fact_key: str = ""      # as in Scene

    @property
    def line(self) -> str:
        """The text at the bottom of the box."""
        return self.fact


@dataclass
class TrainFact:
    name: str
    fact: str
    art: str                # folder in art/
    subject: str            # its entry in facts.json
    fact_key: str           # as in Scene
    line: str = ""          # where it runs, or its usual name


@dataclass
class Box:
    """One box of a box layout. Only one of the four is set. A group with no rows: no trains are due."""
    number: int             # 1 is the first
    special: Special | None = None
    group: Group | None = None
    train: TrainFact | None = None
    groups: list[Group] = field(default_factory=list)      # more than one station, in rows


@dataclass
class Scene:
    title: str
    subtitle: str
    art: str
    caption: str
    fact: str
    fact_key: str             # train and set of the fact, for example "377|fun", or ""
    groups: list[Group]
    special: Special | None
    show_list: bool
    empty_text: str
    note: str                 # bottom left
    updated: str              # bottom right; not part of the fingerprint
    battery: int | None = None
    battery_low: bool = False
    background: str = "orange"
    frame_margin: int = 100   # empty pixels at the top and bottom of the tall pictures
    boxes: list[Box] = field(default_factory=list)      # if there are some, `groups` and `special` are empty
    heading: str = ""         # line and operator of the large train, above its name
    sentence: str = ""        # tall pictures: all the data of the large train in one sentence, below it
    stops: list[str] = field(default_factory=list)      # the way of the large train: its station, each stop, the last stop

    def shown(self) -> dict[str, str]:
        """What the next picture must not show again: the values that `avoid_fact` gives."""
        out = {"big": self.art}
        if self.fact:
            out[self.fact_key] = self.fact
        specials = [s for s in [self.special, *(b.special for b in self.boxes)] if s]
        out |= {f"special{i or ''}": s.title for i, s in enumerate(specials)}
        out |= {s.fact_key: s.fact for s in specials if s.fact}
        for b in self.boxes:
            if b.train:
                out[f"facts{b.number}"] = b.train.art
                out[b.train.fact_key] = b.train.fact
        return out

    def fingerprint(self) -> str:
        """Changes only when the picture has something new to show."""
        d = asdict(self)
        d.pop("updated")
        d.pop("battery")
        return hashlib.sha256(json.dumps(d, sort_keys=True).encode()).hexdigest()[:24]


def _when(d: Departure) -> datetime:
    return local(d.expected) or local(d.scheduled)


FOCUS_LINES = 4     # not more lines than this for a station in a focus time


def _listed(deps: list[Departure], settings: Settings, now: datetime, made: datetime) -> list[Departure]:
    """`made`: the time of the data; a focus time applies from this time, as when the data were read."""
    focused = set(focus.active(settings, made))
    if settings.big_picture == "fact":          # no large train: the list has room for more times
        focused = {d.station_crs for d in deps}
    coming = sorted((d for d in deps if _when(d) >= now), key=_when)
    if settings.list_mode == "count":
        seen: dict[tuple, int] = {}
        out = []
        for d in coming:
            k = (d.station_crs, d.destination)
            seen[k] = seen.get(k, 0) + 1
            if seen[k] <= (focus.PER_PLACE if d.station_crs in focused else settings.per_direction):
                out.append(d)
        return out
    end = now + timedelta(minutes=settings.window_minutes)
    far = now + timedelta(minutes=max(settings.window_minutes, focus.MINUTES))
    return [d for d in coming if _when(d) <= (far if d.station_crs in focused else end)]


def _pick_big(coming: list[Departure], settings: Settings, now: datetime, last: str) -> Departure | None:
    """The next train; but if the last picture showed that type, the first train of a different type."""
    if not coming:
        return None
    if settings.big_picture == "rotate":
        first: dict[str, Departure] = {}
        for d in coming:
            first.setdefault(art_for(d), d)
        kinds = sorted(first)
        slot = int((now - datetime(2020, 1, 1)).total_seconds() // (60 * max(1, settings.interval_minutes)))
        return first[kinds[slot % len(kinds)]]
    return next((d for d in coming if art_for(d) != last), coming[0])


BUS_NAME = "Rail replacement bus"    # the bus drawing is for any such bus: do not give it the name of its model


def _late(d: Departure) -> bool:
    """One minute late or more, or "Delayed" with no time."""
    return not d.cancelled and (d.expected is None or local(d.expected) - local(d.scheduled) >= timedelta(minutes=1))


def _clock(d: Departure) -> str:
    return f"{_when(d):%H:%M}" + (" (late)" if _late(d) else "")


def _subtitle(d: Departure, is_next: bool) -> str:
    kind = "bus" if d.train_class == "BUS" else "tram" if d.operator_code == "TRAM" else "train"
    clock = _clock(d)
    if d.arrives:
        return f"{'Next tram arrives' if is_next else 'Tram arrives'} at {clock}"
    if is_next:
        return f"Next {BUS_NAME.lower() if kind == 'bus' else kind} {clock} to {d.destination}"
    return f"{BUS_NAME + ' ' if kind == 'bus' else ''}{clock} to {d.destination}"


def _sentence(d: Departure, is_next: bool, station: str, line: str, train: str) -> str:
    """The words below the large train, short. The first line is the large one.

    "Off to Y!" / "15:05 from X" / "Z line · Class 1". Parts that are not known are left out.
    Y is where the train ends, so the words are not "Next stop"."""
    clock = _clock(d)
    kind = "bus" if d.train_class == "BUS" else "tram" if d.operator_code == "TRAM" else "train"
    if d.arrives:
        words = [f"Here comes the {kind}!", f"{clock} at {station}"]
    else:
        words = [f"{'Off to' if is_next else 'Going to'} {d.destination}!", f"{clock} from {station}"]
    line = line.removeprefix("the ")
    words.append(" - ".join(p for p in (line, train) if p))
    return "\n".join(w for w in words if w)


def _only_class(d: Departure) -> str:
    """The class of a train when only one class is possible. Empty when the class is not known."""
    if d.train_class == "BUS" or d.operator_code == "TRAM":
        return ""
    found = classes.likely(d.operator_code, d.station_crs, d.coaches, d.destination)
    return class_name(found[0]) if len(found) == 1 else ""


def _where(folder: str, name: str) -> str:
    """The line or the operator of a drawing, for a train card. Empty if the name says it already."""
    op = artwork.operator(folder)
    tube = op.replace("-", " & ").title() if op in TUBE else ""
    where = LINES.get(folder) or (f"{tube} line" if tube else
                                  line_for(op, "", "") or artdata.trains().get(folder, {}).get("label", ""))
    if op == "LO":
        where = "London Overground"
    where = TRAIN_LINES.get(folder, where)
    known = NICKNAMES.get(folder, "")
    if known and known.lower() not in name.lower():
        return " · ".join(p for p in (f"“{known}”", where) if p)
    return "" if where.lower() in name.lower() else where




def _special(snap: Snapshot, settings: Settings, now: datetime, avoid: str | None, used=()) -> Special | None:
    """`used`: titles that the picture already shows."""
    items = [replace(s, when=local(s.when), end=local(s.end)) for s in snap.specials or [snap.special]
             if s and s.title not in used]
    s = choose(items, now, refresh_slot(settings, now), avoid, getattr(settings, "special_hold_hours", 24),
               getattr(settings, "special_until_hour", 20))
    if s is None:
        return None

    def day(t):
        if t.date() == now.date():
            return "Today"
        if t.date() == now.date() + timedelta(days=1):
            return "Tomorrow"
        return f"{t:%a} {t.day} {t:%b}" + (f" {t.year}" if t.year != now.year and (t - now).days > 300 else "")
    if s.end and s.when.date() < now.date():
        date = "Last day today" if s.end.date() == now.date() else f"Until {s.end.day} {s.end:%b}"
    elif s.end:
        date = f"{s.when.day} {s.when:%b} to {s.end.day} {s.end:%b}"
    else:
        date = day(s.when) + (f" {s.when:%H:%M}" if (s.when.hour, s.when.minute) != (0, 0) else "")
    label = "SPECIAL TRAIN"
    if s.may_pass:                  # the route is not published: do not say that it will pass
        label += f" · MAY PASS {s.may_pass.upper()}"
    elif s.near:
        label += " · NEAR HOME"
    return Special(s.title, f"{date} · {s.place}" if s.place else date, picture(s), bool(s.near), label,
                   place=s.place)


@lru_cache(maxsize=1)
def general_facts() -> tuple[tuple[str, str], ...]:
    """(fact, "fun" or "nerdy") about trains in general. The sources are in data/general_facts.json."""
    path = Path(__file__).parent.parent / "data" / "general_facts.json"
    return tuple((e["text"], e.get("kind", "fun")) for e in json.loads(path.read_text("utf-8")))


def general_fact(settings: Settings, now: datetime, avoid: str | None = None) -> str:
    """The fact below the large train: the next one in a mixed order at each refresh, so that a fact comes
    again only after all the others of its set."""
    number, wanted = slot_number(settings, now), getattr(settings, "fact_set", "turns")
    kind = wanted if wanted != "turns" else ("fun", "nerdy")[number % 2]
    if wanted == "turns":
        number //= 2
    pool = [t for t, k in general_facts() if k == kind] or [t for t, _ in general_facts()]
    random.Random(f"general|{kind}").shuffle(pool)
    text = pool[number % len(pool)]
    return pool[(number + 1) % len(pool)] if text == avoid else text


def _train_fact(slot: str, number: int, used: set[str], avoid, fact, kinds_wanted=None) -> TrainFact | None:
    """A train selected at random for box `number`, and one fact. `used`: subjects that the picture already shows."""
    free = [f for f in artwork.all_trains() if artdata.subject(f) not in used | {"BUS"}     # no facts about one bus model
            and (kinds_wanted is None or category(f) in kinds_wanted)]
    last = {avoid(f"facts{i}") for i in range(1, max(LAYOUTS.values()) + 1)}
    rng = random.Random(f"facts{number}|{slot}")
    rng.shuffle(free)
    for folder in sorted(free, key=lambda f: f in last):        # the trains of the last picture come last
        subject = artdata.subject(folder)
        if found := fact(subject, number, artwork.operator(folder)):
            name, text, key = found
            return TrainFact(name, text, folder, subject, key, _where(folder, name))
    return None


def _boxes(kinds: list[str], groups: dict[str, Group], specials, slot: str, big_art: str, avoid, fact,
           kinds_wanted=None) -> list[Box]:
    """Fill the boxes. A box that has nothing to show gets a train fact.

    groups: {station code: group}, in the order of the stations. specials(avoid, used) gives a special train.
    fact(subject, box number, operator) gives a name, a fact and its key."""
    fixed = [k.partition(":")[2] if k.partition(":")[2] in groups else "" for k in kinds]
    free = [c for c in groups if c not in fixed]
    boxes, titles, folders = [], [], []
    for i, kind in enumerate(kinds):
        box = Box(i + 1)
        if kind == "special":
            box.special = specials(avoid(f"special{len(titles) or ''}"), titles)
            if box.special:
                key = f"place{box.number}"
                if found := place_facts(box.special.title, box.special.place):
                    last = avoid(key)
                    text = random.Random(f"{key}|{slot}").choice([t for t in found if t != last] or found)
                    box.special = replace(box.special, fact=text, fact_key=key)
                titles.append(box.special.title)
                folders.append(box.special.art)
        elif kind.partition(":")[0] == "station" and (code := fixed[i] or (free.pop(0) if free else "")):
            box.group = groups[code]
        boxes.append(box)
    for box, kind in zip(boxes, kinds):
        name, _, codes = kind.partition(":")
        if name == "stations":
            if codes:
                box.groups = [g for c, g in groups.items() if c in codes.split(",")]
            else:       # all the stations that no other box shows
                taken = {b.group.station for b in boxes if b.group}
                listed = {c for k in kinds if k.startswith("stations:") for c in k[9:].split(",")}
                box.groups = [g for c, g in groups.items() if c not in listed and g.station not in taken]
    big = drawing(big_art)
    used = {artdata.subject(f) for f in folders} | ({big.subject} if big else set())
    for box in boxes:
        if not box.special and not box.group and not box.groups:
            box.train = _train_fact(slot, box.number, used, avoid, fact, kinds_wanted)
            if box.train:
                used |= {box.train.subject, box.train.fact}
    return [b for b in boxes if b.special or b.group or b.groups or b.train]


def refresh_slot(settings: Settings, now: datetime) -> str:
    """Name of the time between two refreshes. In this time, the fact and the special train do not change."""
    return f"{slot_start(settings, local(now)):%Y-%m-%d %H:%M}"


def _fact_finder(settings: Settings, now: datetime, avoid):
    """fact(subject, place, operator) -> (name, fact, key) or None. place: 0 is the large train, 1 is box 1, ...

    If the sets take turns, the set of a place changes at each refresh, and two places side by side are different.
    The last fact of a train is known for each set, so a fact does not come two times, also when the sets take turns."""
    slot, wanted = refresh_slot(settings, now), getattr(settings, "fact_set", "turns")

    def fact(subject, place, operator=""):
        kind = wanted if wanted != "turns" else ("fun", "nerdy")[(slot_number(settings, now) + place) % 2]
        kind = fact_kind(subject, kind, operator)
        key = f"{subject}|{kind}"
        found = name_and_fact(subject, slot, avoid(key), operator, kind)
        return found and (*found, key)
    return fact


def _data(snap: Snapshot, now: datetime) -> tuple[list[str], list[Departure], datetime]:
    """(station codes, their departures, first minute of the picture). `now` is local."""
    order = list(dict.fromkeys([s.crs for s in snap.stations] + [d.station_crs for d in snap.departures]))[:MAX_STATIONS]
    # The picture says "as at" the time of the data: a train that left before that minute is not shown.
    # Data from before the refresh (a picture made early) does not change the start.
    start = max(now, local(snap.generated).replace(second=0, microsecond=0))
    return order, [d for d in snap.departures if d.station_crs in order], start


def large_train(snap: Snapshot, settings: Settings, now: datetime, last: str = "") -> tuple[Departure | None, bool]:
    """(the departure for the large picture or None, True if it is the next train). `last`: the last large drawing."""
    now = local(now)
    order, departures, start = _data(snap, now)
    running = sorted((d for d in departures if not d.cancelled and _when(d) >= start), key=_when)
    # the large train must be one that there is time to get to
    travel = settings.travel_minutes
    reach = [d for d in running if _when(d) >= start + timedelta(minutes=travel.get(d.station_crs, 0))] or running
    in_reach = [d for d in _listed(departures, settings, start, local(snap.generated)) if not d.cancelled and d in reach]
    big = _pick_big(in_reach if settings.big_picture == "rotate" and in_reach else reach, settings, now, last)
    if last != "BUS" and any(c in order for c in snap.buses) and (big is None or art_for(big) == last):
        return None, False              # buses with no times: also a different picture
    return big, bool(reach) and big is reach[0]


def build_scene(snap: Snapshot, settings: Settings, now: datetime, battery: int | None = None,
                force_art: str | None = None, avoid_fact=lambda key: None) -> Scene:
    """`avoid_fact(key)` gives the last fact of that train, so that it does not come two times.
    The key has the train and the set: "377|fun". `avoid_fact("special")` gives the name of the last special train, and `avoid_fact("big")` the last large drawing.
    All the keys are in Scene.shown()."""
    now = local(now)
    names = {s.crs: s.name for s in snap.stations}
    order, departures, start = _data(snap, now)
    listed = _listed(departures, settings, start, local(snap.generated))
    last = avoid_fact("big") or ""
    big, is_next = large_train(snap, settings, now, last)
    buses = [c for c in snap.buses if c in order]

    operator = line = sentence = ""
    if big:
        if big.train_class != "BUS":
            line = heading(big.operator_code, big.operator, big.station_crs, big.destination)
        title = names.get(big.station_crs, big.station_crs)
        subtitle = _subtitle(big, is_next)
        art, key = art_for(big), class_key(big.train_class)
        if not (big.train_class or big.possible_class) and big.operator_code != "TRAM":
            # the picture shows one of the classes that the words give
            likely = classes.likely(big.operator_code, big.station_crs, big.coaches, big.destination)
            drawn = [key_for(class_key(k), big.operator_code) for k in likely]
            if drawn and art not in drawn:
                art = drawn[0]
        if art == PLAIN:
            key = None                  # a class name below a train that does not look like it is not correct
        operator = big.operator_code
        caption = big.operator or "Train" if key is None else class_name(key)
    elif buses:
        title, subtitle = names.get(buses[0], buses[0]), "Buses replace trams now"
        art, key, caption = "BUS", "BUS", BUS_NAME
    else:
        title = snap.stations[0].name if snap.stations else "Trains"
        subtitle = "Live train times are not available now" if snap.error else "No trains are due now"
        # a class that is a number: not a tram, a bus or a special train
        kinds = [k for k, d in drawings().items() if d.classes and d.classes[0].isdigit() and k != last] or [PLAIN]
        art, key, caption = random.Random(f"big|{refresh_slot(settings, now)}").choice(kinds), None, "Train"
    if force_art:
        art, line = force_art, ""
    if force_art or not (big or buses):
        if d := drawing(art):
            key, operator = d.subject, next(iter(d.operators), "")
            caption = {"steam": "Steam train", "pullman": "Pullman train", PLAIN: "Train"}.get(art) or class_name(key)
    # A fact is for the real class only, not for a similar train that uses the same drawing.
    find_fact = _fact_finder(settings, now, avoid_fact)
    if found := find_fact(key, 0, operator):
        caption = found[0]
    if key == "BUS":
        caption = BUS_NAME
    # The fact below the large train is about trains in general. The boxes have the facts about the pictures.
    fact_key = "general"
    fact = general_fact(settings, now, avoid_fact(fact_key))
    if line == caption:             # a train with no class name: the operator is its name
        line = ""
    if big:
        if force_art:       # a train chosen for the preview: the same layout; the line of the real train does not apply
            track, train = "", caption
        else:
            track = line_for(big.operator_code, big.station_crs, big.destination) if big.train_class != "BUS" else ""
            train = BUS_NAME if big.train_class == "BUS" else class_name(key) if key else _only_class(big)
        sentence = _sentence(big, is_next, title, track, train)

    about = None                        # a train fact in the large area, not the next train
    if settings.big_picture == "fact" and not force_art:
        shown = drawing(last)
        about = _train_fact(refresh_slot(settings, now), 0, {shown.subject} if shown else set(), avoid_fact, find_fact,
                            settings.random_kinds)
    if about:
        art, caption, fact, fact_key = about.art, about.name, about.fact, about.fact_key
        title, subtitle, line = "Train fact", about.name, about.line
        sentence = "\n".join(filter(None, ("Train fact", about.name, about.line)))

    focused = set(focus.active(settings, local(snap.generated)))
    by_station: dict[str, Group] = {}
    for crs in order:
        rows: dict[tuple, Row] = {}
        for d in listed:
            if d.station_crs == crs:
                r = rows.setdefault((d.destination, d.train_class == "BUS"), Row(d.destination, art_for(d)))
                shown = local(d.scheduled) if d.cancelled else _when(d)
                r.times.append(Time(f"{shown:%H:%M}", _late(d), d.cancelled))
        if crs in buses and not rows:
            rows[("", True)] = Row("Buses replace trams", "BUS")
        by_station[crs] = Group(names.get(crs, crs), list(rows.values()))
        if crs in focused or about:     # there is free space: more lines of times
            before = len({place for at, place in snap.places if at == crs})
            need = sum(-(-len(r.times) // 4) for r in rows.values())
            by_station[crs].lines = min(FOCUS_LINES, need if about else min(before, need))
    for crs, group in by_station.items():       # say which places of the focus time have no train
        for today in (True, False):
            names_ = [n for c, n, t in snap.missing if c == crs and t == today]
            if names_:
                when = "today" if today else f"in the next {focus.MINUTES} minutes"
                group.rows.append(Row(f"No trains to {' or '.join(names_)} {when}", ""))
    groups = [g for g in by_station.values() if g.rows]

    def special(avoid, used=()):
        return _special(snap, settings, now, avoid, used)
    boxes = []
    if n := LAYOUTS.get(getattr(settings, "layout", ""), 0):
        boxes = _boxes(settings.boxes[:n], by_station, special, refresh_slot(settings, now), art, avoid_fact, find_fact,
                       getattr(settings, "random_kinds", None))
        if about:       # the large area has the train fact: no small ones, so the stations get the room
            boxes = [b for b in boxes if not b.train]
        groups = [] if boxes else groups     # all the boxes were train facts: keep the list

    # Only fixed text goes on the picture: an error message could hold private data.
    example = snap.demo or snap.timetable          # not live times: the picture must say so
    rail = {d.station_crs for d in departures if d.operator_code != "TRAM"}
    note = EXAMPLE_NOTE if example else BACKUP_NOTE if snap.backup and rail <= set(snap.backup) \
        else f"{PART_NOTE} - {'Realtime Trains' if snap.source == 'rtt' else 'National Rail Enquiries'}, TfL Open Data" if snap.backup \
        else "Live times are not available" if snap.error and not departures \
        else "Powered by Realtime Trains and TfL Open Data" if snap.source == "rtt" and (buses or any(d.operator_code == "TRAM" for d in departures)) \
        else "Powered by Realtime Trains" if snap.source == "rtt" \
        else "Powered by National Rail Enquiries and TfL Open Data" if any(d.operator_code == "TRAM" for d in departures) or buses \
        else "Powered by National Rail Enquiries"
    stops = [title, *big.stops] if big and big.stops and not about else []
    low = battery is not None and 0 < battery < 20
    return Scene(title, subtitle, art, caption, fact, fact_key if fact else "", groups,
                 special(avoid_fact("special")) if settings.show_special and not boxes else None,
                 settings.show_list,
                 "Live train times are not available now" if snap.error
                 else f"No trains in the next {settings.window_minutes} minutes" if settings.list_mode == "window"
                 else "No trains are due now",
                 note, f"{'Made' if example or snap.backup else 'Train times as'} at {local(snap.generated):%H:%M}", battery, low,
                 getattr(settings, "background", "orange"), getattr(settings, "frame_margin", 100), boxes, line, sentence, stops)
