"""Which special train goes on the picture.

- A train that is near home, or can pass near home, stays from `special_hold_hours` before its time
  until it has gone past.
- Else a train at a watched station in the next 24 hours goes first.
- At other times, each refresh shows a different train, selected at random.

And which drawing it gets: `picture`.
"""
from __future__ import annotations

import json
import random
import re
from datetime import datetime, time, timedelta
from functools import lru_cache
from pathlib import Path

from . import artdata
from .categories import category
from .model import SpecialTrain

PASSED = timedelta(minutes=15)      # a train can be late
AHEAD = timedelta(days=14)          # show only trains in the next two weeks
WATCH_AHEAD = timedelta(hours=24)   # a train at a watched station goes before other trains for this long


def gone_at(s: SpecialTrain, until_hour: int = 20) -> datetime:
    """From this time, the train is not shown. Times are London time without a zone."""
    day_end = datetime.combine((s.end or s.when).date(), time.max)
    if s.end:
        return day_end
    if s.time_known:
        return s.when + PASSED
    if s.near:                      # the return trip can be in the evening
        return max(datetime.combine(s.when.date(), time(until_hour)), s.when + PASSED)
    return day_end if s.when.time() == time.min else s.when


def choose(items: list[SpecialTrain], now: datetime, slot: str, avoid: str | None = None,
           hold_hours: int = 24, until_hour: int = 20) -> SpecialTrain | None:
    """`slot` is the refresh time slot: the same slot and `avoid` (the last title) give the same train."""
    coming = sorted((s for s in items if now < gone_at(s, until_hour)), key=lambda s: (s.when, s.title))
    held = [s for s in coming if s.near and hold_hours and s.when - now <= timedelta(hours=hold_hours)]
    if held:                        # the same train can be in two lists: the one with a known time is better
        return min(held, key=lambda s: (s.when.date(), not s.time_known, s.when))
    watched = [s for s in coming if s.watched and s.when - now <= WATCH_AHEAD]
    coming = watched or [s for s in coming if s.when - now <= AHEAD] or coming[:1]   # none soon: show the next one
    titles = list(dict.fromkeys(s.title for s in coming))
    if not titles:
        return None
    title = random.Random(f"special|{slot}").choice([t for t in titles if t != avoid] or titles)
    return next(s for s in coming if s.title == title)      # the next date of that train


PULLMAN = "british-pullman"         # only for Pullman trains
GENERIC = "jacobite"                # a Black Five: 842 were built, for trains in many parts of the country


def _heritage() -> dict[str, dict]:
    """The drawings of real special trains, with their lines in trains.json."""
    return {f: t for f, t in artdata.trains().items() if category(f) == "steam"}


def _names(folder: str, line: dict) -> set[str]:
    """Words in a title that mean this engine, from its name in facts.json and from "names" in trains.json.

    "Hagley Hall" -> itself. "Wyddfa, No. 3" -> itself, wyddfa. "Pannier tank 5775" -> itself, 5775.
    Not the name of a railway: "Talyllyn Festive Steam" does not say that the engine Talyllyn is there."""
    name = artdata.facts().get(folder, {}).get("name", "").lower()
    name, _, engine_type = name.partition(": ")         # "The Jacobite: Black Five": the type does not mean this train
    if engine_type:
        name = name.removeprefix("the ")
    parts = {part.strip() for part in name.split(",")}
    railway = line.get("label", "").lower().split()
    found = {p for p in parts if not p.startswith("no. ") and not set(p.split()) <= set(railway)}
    found |= {name, *re.findall(r"\b\d{4,}\b", name), *(str(n).lower() for n in line.get("names", []))}
    return found - {""}


@lru_cache(maxsize=1)
def names() -> dict[str, str]:
    """{words in a title: folder in art/}, from the data of the drawings. The longest words come first."""
    pairs = [(n, f) for f, line in _heritage().items() for n in _names(f, line)]
    return dict(sorted(pairs, key=lambda x: (-len(x[0]), x[0])))


def _has(words: str, text: str) -> bool:
    return bool(re.search(rf"(?<!\w){re.escape(words)}(?! of\b)(?!\w)", text))      # not "The Earl of Merioneth"


def named(s: SpecialTrain) -> str:
    """Folder in art/ of the engine or train that the list or the title names, or ""."""
    if s.engine:
        return s.engine
    title = s.title.lower()
    if found := next((folder for words, folder in names().items() if folder != PULLMAN and _has(words, title)), ""):
        return found
    if s.kind == "steam" and "british pullman" in title:
        return "clan-line"
    return PULLMAN if s.kind == "pullman" or _has("pullman", title) else ""


def of_railway(s: SpecialTrain) -> str:
    """Folder in art/ of an engine that lives at the railway of this train, or "". The newest drawing wins.

    The start station is sufficient only for a steam train: a main line train can start at the same station."""
    text, town = f"{s.title} {s.place}".lower(), re.split(r",| \(", s.place)[0].strip().lower()
    homes = {f: t for f, t in reversed(_heritage().items()) if t.get("label")}
    return (next((f for f, t in homes.items() if s.kind == "steam" and t["station"].lower() == town), "")
            or next((f for f, t in homes.items() if _has(t["label"].lower(), text)), ""))


def picture(s: SpecialTrain) -> str:
    """Folder in art/: the engine with that name, or an engine of that railway, or a usual steam train."""
    return named(s) or of_railway(s) or GENERIC


@lru_cache(maxsize=1)
def _places() -> list[dict]:
    """Facts about the lines and places of the special trains, with their sources."""
    return json.loads((Path(__file__).parent / "data" / "places.json").read_text("utf-8"))


def place_facts(title: str, place: str) -> list[str]:
    """Facts about where the train runs. A route in the title is better than the start station."""
    here = [e for e in _places() if place in e["places"]]
    found = [e for e in here if e.get("title_has") and e["title_has"] in title.lower()] \
        or [e for e in here if not e.get("title_has")]
    return [f["text"] for e in found[:1] for f in e["facts"]]
