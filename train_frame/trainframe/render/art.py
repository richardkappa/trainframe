"""Load the train drawings from the folder art/ (one folder for each train).

art/class378-overground/cutout.svg   the drawing, no background, no rail
art/class378-overground/portrait.svg the poster; its background and title colours are used
art/class378-overground/icon.svg     the small toy train, 108 x 44 pixels
art/clan-line/strip.svg              the complete special train, for the special-train box
art/batches/*/trains.json            operator and class of each drawing (see trainframe/artdata.py)
art/batches/*/whole.json             how to make the complete train from the drawing of its front
art/batches/*/facts.json             the name and the facts of each class
art/trainart.py                      the text below the train

Units in a drawing: 1 unit is about 1 cm, the rail is at y=384, the front of the train is at x=0.
"""
from __future__ import annotations

import importlib.util
import io
import itertools
import os
import random
import re
from dataclasses import dataclass
from functools import lru_cache

from PIL import Image

from .. import artdata
from ..artdata import ART_DIR, PLAIN
from ..specials import GENERIC
from . import raster


_ids = itertools.count(1)


@dataclass(frozen=True)
class Drawing:
    key: str
    folder: str
    body: str               # SVG shapes, without the rail
    background: str | None  # hex colours of the poster
    ink: str | None
    icon: str | None = None # SVG shapes of the small train, 108 x 44 units
    classes: tuple[str, ...] = ()       # empty for a special train
    operators: tuple[str, ...] = ()
    subject: str = ""       # its entry in facts.json


@lru_cache(maxsize=1)
def drawings() -> dict[str, Drawing]:
    """{key: drawing}. The key is the class; a second drawing of a class has the operator too: "158", "158-SR".

    A line in trains.json with no class and no "key" (a steam train) is not here: see all_trains().
    """
    found: dict[str, Drawing] = {}
    for name, line in artdata.trains().items():
        folder, classes, operators = ART_DIR / name, tuple(line.get("classes") or ()), tuple(line.get("operators") or ())
        key = line.get("key") or (classes[0] if classes else None)
        if key in found and operators:
            key = f"{key}-{operators[0]}"
        if not key or key in found:
            continue
        if d := _load(key, name):
            found[key] = d
    return found


def _load(key: str, name: str) -> Drawing | None:
    line = artdata.trains()[name]
    folder, classes, operators = ART_DIR / name, tuple(line.get("classes") or ()), tuple(line.get("operators") or ())
    try:
        svg = (folder / "cutout.svg").read_text()
        body = re.fullmatch(r"<svg[^>]*><g transform=[^>]*>(.*)</g></svg>\s*", svg, re.S)[1]
    except (OSError, TypeError):
        print(f"art/{folder.name}: cutout.svg is not usable", flush=True)
        return None
    bg = ink = None
    try:
        poster = (folder / "portrait.svg").read_text()
        bg = re.search(r'<rect [^>]*fill="(#[0-9a-f]{6})"', poster)[1]
        ink = re.search(r'<text [^>]*fill="(#[0-9a-f]{6})"', poster)[1]
    except (OSError, TypeError):
        pass
    icon = None
    try:
        icon = re.fullmatch(r"<svg[^>]*><g>(.*)</g></svg>\s*", (folder / "icon.svg").read_text(), re.S)[1]
    except (OSError, TypeError):
        if classes:         # freight and work trains have no toy train
            print(f"art/{folder.name}: icon.svg is not usable", flush=True)
    return Drawing(key, name, body, bg, ink, icon, classes, operators, artdata.subject(name))


@lru_cache(maxsize=32)
def drawing(key: str) -> Drawing | None:
    """A drawing by its key, or by its folder (also a freight or work train, which has no class)."""
    if d := drawings().get(key):
        return d
    if key not in artdata.trains():
        return None
    return next((d for d in drawings().values() if d.folder == key), None) or _load(key, key)


def shapes(key: str) -> str | None:
    """The drawing with its own clip names, so that a picture can hold two trains."""
    d = drawing(key)
    return _own_names(d.body) if d else None


def icon(key: str) -> str | None:
    """The small toy train, or None if there is no icon.svg."""
    d = drawing(key)
    return _own_names(d.icon) if d and d.icon else None


@lru_cache(maxsize=32)
def _strip(folder: str) -> str | None:
    try:
        return re.fullmatch(r"<svg[^>]*><g transform=[^>]*>(.*)</g></svg>\s*", (ART_DIR / folder / "strip.svg").read_text(), re.S)[1]
    except (OSError, TypeError):
        return None


def _attr(tag: str, name: str, value: str) -> str:
    return re.sub(rf'{name}="[^"]*"', f'{name}="{value}"', tag)


def _right_way_round(m: re.Match) -> str:
    """A text in a mirrored drawing: mirror it again at its own place, so that people can read it."""
    tag, x = m[0], float(re.search(r' x="([\d.-]+)"', m[0])[1])
    if 'text-anchor="middle"' not in tag:
        tag = _attr(tag, "text-anchor", "start" if 'text-anchor="end"' in tag else "end")
    return tag.replace("<text ", f'<text transform="translate({2*x:g},0) scale(-1,1)" ', 1)


@lru_cache(maxsize=64)
def _full(folder: str) -> str | None:
    try:
        poster = (ART_DIR / folder / "portrait.svg").read_text()
        return re.search(r'<g transform="translate[^>]*>(.*)</g></svg>\s*$', poster, re.S)[1]
    except (OSError, TypeError):
        return None


def all_trains() -> list[str]:
    """Folders of all the drawings, also those that no train in the list uses. Not the plain train."""
    return sorted(f for f, line in artdata.trains().items()
                  if line.get("key") != PLAIN and (ART_DIR / f / "portrait.svg").exists())


def station(folder: str) -> str:
    """A large station that the train goes through (or the home of an engine), or ""."""
    return artdata.trains().get(folder, {}).get("station", "")


def full(folder: str, mirror: bool = False) -> str | None:
    """The drawing with its rail and the next vehicle. mirror: it goes to the right; the letters stay readable."""
    body = _full(folder)
    if body is None:
        return None
    if mirror:
        body = re.sub(r"<text [^>]*>", _right_way_round, body)
    return _own_names(body)


@dataclass(frozen=True)
class Whole:
    """How to make a complete train from the drawing of its front (art/batches/*/whole.json). All the values are x in the drawing."""
    front: tuple[int, int]              # drawn one time: the engine, or the vehicle with the cab
    car: tuple[int, int] | None = None  # one coach or wagon behind it; it can come more than one time
    half: bool = False                  # `car` is only the first half of the coach: the second half is its mirror image
    back: bool = False                  # the front comes again at the end, as a mirror image
    most: int = 0                       # largest number of cars
    top: int = -34                      # y of the highest part
    view: int = 0                       # width that the large picture shows, if the front is long (engine and coach)
    coach: bool = False  # `car` is the rear half of a carriage (a high-speed train: one engine, then carriages)
    least: int = 0                      # smallest number of cars in the large picture

    def length(self, cars: int) -> int:
        a, b = self.car or (0, 0)
        return (self.front[1] - self.front[0]) * (1 + self.back) + (b - a) * (1 + self.half) * cars


def _solid(body: str) -> str:
    """For a small size: thick lines, and full colours where the dots of an ink would be larger than the part."""
    for old, new in SOLID.items():
        body = body.replace(old, new)
    return re.sub(r'stroke-width="([\d.]+)"', lambda m: f'stroke-width="{max(5.6, float(m[1])):g}"', body)


SOLID = {"#7b8393": "#f3f1ea", "#565d6b": "#2f3440", "#4a505e": "#2f3440"}      # SHINE, GLASS and STEEL to WHITE and BAND


_RAIL = re.compile(r'<path d="M-?\d+,389 [^"]*389Z"[^>]*/>')       # as Pen.rail() in art/trainart.py


@lru_cache(maxsize=32)
def _side(folder: str, small: bool) -> str | None:
    """The drawing and what comes after it, without the rail."""
    body = _strip(folder) if small else _full(folder)
    if body is None:
        body = _full(folder) and _solid(_full(folder)) if small else _strip(folder)
    return body and _RAIL.sub("", body)


@lru_cache(maxsize=256)
def whole(folder: str) -> Whole | None:
    """The parts of the complete train. A drawing with no line in whole.json is used as it is, one time."""
    if not _side(folder, True):
        return None
    line = artdata.whole().get(folder)
    try:
        front, car = tuple(line["front"]), tuple(line.get("car") or ()) or None
        return Whole(front, car, bool(line.get("half")), bool(line.get("back")), int(line.get("most", 9)) if car else 0, int(line["top"]), int(line.get("view", 0)), bool(line.get("coach")), int(line.get("least", 0)))
    except (KeyError, TypeError, ValueError):
        return _measure(folder)


def _measure(folder: str) -> Whole:
    w, up = 5400, 300
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="700" viewBox="-100 -{up} {w} 700">{_side(folder, True)}</svg>')
    with Image.open(io.BytesIO(raster.svg_to_png(svg, w // 4, 175))) as im:
        x0, y0, x1, _ = im.convert("RGBA").getchannel("A").getbbox() or (25, 75, 500, 170)
    return Whole((x0 * 4 - 102, x1 * 4 - 98), top=y0 * 4 - up - 2)


def side_view(folder: str, cars: int, small: bool = True) -> str:
    """The complete train with `cars` coaches or wagons, no rail. Its left end is at x = 0, the rail top at y = 384."""
    t, body, n = whole(folder), _own_names(_side(folder, small)), next(_ids)
    out = [f'<defs><g id="w{n}">{body}</g>']
    for name, part, joint in (("f", t.front, t.back and not cars), ("c", t.car, t.half)):
        if part:                # a little more, so that there is no thin line where a part touches its mirror image
            out.append(f'<clipPath id="w{n}{name}"><rect x="{part[0]}" y="-300" width="{part[1] - part[0] + (6 if joint else 1)}" height="700"/></clipPath>')
    out.append("</defs>")

    def put(name, part, x, mirror=False):
        move = f"translate({x + part[1]},0) scale(-1,1)" if mirror else f"translate({x - part[0]},0)"
        out.append(f'<g transform="{move}"><g clip-path="url(#w{n}{name})"><use href="#w{n}"/></g></g>')
        return x + part[1] - part[0]
    x = put("f", t.front, 0)
    for _ in range(cars):
        if t.coach:             # the car is the rear half of a carriage: first its mirror image, for the front half
            x = put("c", t.car, x, True)
        x = put("c", t.car, x)
        if t.half and not t.coach:
            x = put("c", t.car, x, True)
    if t.back:
        put("f", t.front, x, True)
    return "".join(out)


def for_special(folder: str) -> str:
    """The drawing for the special-train box: the train, or a usual steam train if it has no strip.svg."""
    return folder if _strip(folder) else GENERIC


@lru_cache(maxsize=64)
def background(folder: str) -> str | None:
    """Hex colour of the poster."""
    try:
        return re.search(r'<rect [^>]*fill="(#[0-9a-f]{6})"', (ART_DIR / folder / "portrait.svg").read_text())[1]
    except (OSError, TypeError):
        return None


def operator(folder: str) -> str:
    return next(iter(artdata.trains().get(folder, {}).get("operators") or []), "")


def folder_name(folder: str) -> str:
    try:
        return _trainart().load_facts()[artdata.subject(folder)]["name"]
    except Exception:
        return folder.replace("-", " ").title()


def _own_names(body: str) -> str:
    n = next(_ids)
    return re.sub(r'(id="|url\(#)([\w-]+)', rf"\g<1>t{n}-\g<2>", body)


def known_classes() -> frozenset[str]:
    """All the classes that have a drawing, also words such as "CR4000"."""
    return frozenset(c for d in drawings().values() for c in d.classes)


def key_for(train_class: str | None, operator_code: str) -> str:
    """Drawing for a train. The first one that exists:

    1. this class of this operator, 2. a similar class of this operator, 3. this class of a different operator,
    4. a similar class of a different operator, 5. the usual train of the operator, 6. the plain train.
    """
    have, rules = list(drawings().values()), artdata.rules()
    if not have:
        return train_class or PLAIN

    def find(wanted, any_operator):
        return next((d.key for d in have if wanted and wanted in d.classes
                     and (any_operator or operator_code in d.operators)), None)
    similar, usual = rules["similar"].get(train_class or ""), rules["usual"].get(operator_code)
    return (find(train_class, False) or find(similar, False) or find(train_class, True) or find(similar, True)
            or find(usual, False) or find(usual, True) or PLAIN)


@lru_cache(maxsize=1)
def _trainart():
    """art/trainart.py, or None. It finds its font with fc-match, so it must see our fonts."""
    try:
        os.environ["FONTCONFIG_FILE"] = raster.font_config()
        spec = importlib.util.spec_from_file_location("trainframe_trainart", ART_DIR / "trainart.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module
    except Exception as e:      # the pictures must work without it
        print(f"art/trainart.py is not usable: {type(e).__name__}", flush=True)
        return None


def fact_kind(subject: str | None, wanted: str, operator: str = "") -> str:
    """The set of facts to use, "nerdy" or "fun": the wanted one, or the other one if this train has no such facts."""
    try:
        if not _trainart().fact_texts(subject, wanted, operator):
            return "fun" if wanted == "nerdy" else "nerdy"
    except Exception:           # name_and_fact handles a bad file
        pass
    return wanted


def name_and_fact(subject: str | None, slot: str, avoid: str | None = None, operator: str = "",
                  kind: str = "nerdy") -> tuple[str, str] | None:
    """(name, fact) for a real class or a special train; None if facts.json has nothing for it.

    `slot` is the refresh time slot. The same slot and `avoid` always give the same fact.
    """
    if not subject or _trainart() is None:
        return None
    try:
        return _trainart().pick_fact(subject, avoid, random.Random(f"{subject}|{slot}"), operator, kind)
    except Exception as e:      # no file, a bad file, or no entry for this train
        if not isinstance(e, KeyError):
            print(f"the facts are not usable: {type(e).__name__}", flush=True)
        return None


def caption(name, fact, **layout) -> str | None:
    """SVG text for the name and the fact, or None if it is not possible."""
    if _trainart() is None:
        return None
    try:
        return _trainart().caption_svg(name, fact, **layout)[0]
    except Exception as e:
        print(f"caption: {type(e).__name__}", flush=True)
        return None
