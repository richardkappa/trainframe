"""python3 -m tools.preview_poster [settings.json] [out.png] [seed]: 20 frame pictures on one sheet, to check a version.

Each picture tests different settings (layout, large picture, focus time, buses, night...), with trains and a time
that are selected at random. So each poster is different from the last one. The line above each picture says what
it tests. The seed is printed: give it again to make the same poster. Uses no network. All the times are invented.
Give your own settings.json (from /data of the app) to see your own stations.
"""
import io
import json
import random
import sys
from dataclasses import fields, replace
from datetime import datetime, timedelta

from PIL import Image, ImageDraw

from trainframe import render
from trainframe.categories import category
from trainframe.data import get_snapshot
from trainframe.render import art
from trainframe.render.styles.orange_side.inks import BACKGROUNDS
from trainframe.settings import AppSettings

CELL = (600, 800)
EXAMPLE = ["KGX", "STP"]


def boxes(kinds: list[str]) -> dict:
    """The settings of a layout with these boxes."""
    return {"layout": f"boxes{len(kinds)}", "boxes": kinds + ["facts"] * (4 - len(kinds))}


def scenarios(own: list[str], rng: random.Random) -> list[tuple[str, dict, str]]:
    """20 of (what it tests, settings, a change to the data)."""
    stations = own or EXAMPLE
    a, b = rng.sample(stations, 2) if len(stations) > 1 else (stations[0], stations[0])
    cards = [f"station:{a}", f"station:{b}"]

    def mix(*kinds):
        return boxes(rng.sample(list(kinds), len(kinds)))
    return [
        ("Next train, 1 box", boxes(["stations"]), ""),
        ("Next train, 2 boxes", mix("stations", "facts"), ""),
        ("Next train, 3 boxes", mix("stations", "special", "facts"), ""),
        ("Next train, 4 boxes", mix(*cards, "special", "facts"), ""),
        ("Special train and train list", {"layout": "classic", "show_list": True}, ""),
        ("Special train, no list", {"layout": "classic", "show_list": False}, ""),
        ("Big train fact, 4 boxes", {**mix(*cards, "special", "facts"), "big_picture": "fact"}, ""),
        ("Big train fact, 2 boxes", {**mix("stations", "special"), "big_picture": "fact"}, ""),
        ("Big train fact, train list", {"layout": "classic", "big_picture": "fact"}, ""),
        ("Each type of train in turn", {**mix("stations", "facts", "special"), "big_picture": "rotate"}, "free"),
        ("20 minutes to get there", {**mix("stations", "facts"), "travel_minutes": {s: 20 for s in stations}}, "free"),
        ("Focus time", mix("stations", "special", "facts"), "focus"),
        ("Focus time, a place with no train today", mix(*cards, "facts"), "missing"),
        ("Rail replacement bus", mix("stations", "facts"), "bus"),
        ("Buses replace trams, no times", mix("facts", "special"), "nobuses"),
        ("No trains are due", mix("stations", "facts", "facts"), "none"),
        ("Count of trains to each place", {**mix("stations", "facts"), "list_mode": "count", "per_direction": 3}, ""),
        ("Example stations, work and freight facts", {**mix("stations", "facts", "facts"), "stations": EXAMPLE,
                                                      "random_kinds": ["work", "freight"]}, ""),
        ("Low battery", mix(*cards, "special"), "low"),
        ("Night picture", {}, "night"),
    ]


def pictures(values: dict, seed: int):
    """(line above the picture, picture as the frame shows it)."""
    rng = random.Random(seed)
    own = list(values.get("stations") or [])
    pool: dict[str, list[str]] = {}
    for folder in art.all_trains():
        pool.setdefault(category(folder), []).append(folder)
    for trains in pool.values():
        rng.shuffle(trains)
    kinds = sorted(pool)
    rng.shuffle(kinds)
    facts: dict[str, str] = {}                  # the last fact of each set, so that it does not come two times
    for number, (label, extra, change) in enumerate(scenarios(own, rng)):
        chosen = {"background": rng.choice(["train", "train", *BACKGROUNDS]), "fact_set": rng.choice(["turns", "fun", "nerdy"]),
                  **extra}
        settings = AppSettings(**{**values, "focus_times": [], "travel_minutes": {}, "big_picture": "next",
                                  "list_mode": "window", **chosen, "demo": True})
        now = datetime(2027, 2, 1) + timedelta(days=rng.randrange(330), hours=rng.randrange(6, 21),
                                               minutes=15 * rng.randrange(4))
        battery = 12 if change == "low" else 80
        if change == "night":
            scene = render.build_night(now.replace(hour=21, minute=0), battery, settings.frame_margin, {})
            yield label, Image.open(io.BytesIO(render.render_frame(scene, settings.style, "looks"))).convert("RGB")
            continue
        snap = get_snapshot(settings, now)
        if change in ("focus", "missing"):
            to = {crs: sorted({d.destination for d in snap.departures if d.station_crs == crs})[:1]
                  for crs in settings.stations or EXAMPLE}
            if change == "missing":
                to = {crs: places + ["Inverness"] for crs, places in to.items()}
            settings = replace(settings, focus_times=[{"days": "all", "from": "00:00", "to": "23:59", "stations": to}])
            snap = get_snapshot(settings, now)
            snap.missing = [(crs, place, True) for crs, place, _ in snap.missing]
        elif change == "bus" and snap.departures:
            snap.departures[0].train_class = "BUS"
        elif change == "nobuses":
            snap.departures, snap.buses = [], [s.crs for s in snap.stations][:1]
        elif change == "none":
            snap.departures = []
        # a different train at the top each time, except where the app must select it
        force = None
        if settings.big_picture == "next" and change not in ("free", "bus", "nobuses", "none", "missing", "focus"):
            train = pool[kinds[number % len(kinds)]].pop(0)
            force, label = train, f"{label}: {train}"
        scene = render.build_scene(snap, settings, now, battery, force_art=force, avoid_fact=facts.get)
        facts.update(scene.shown())
        yield label, Image.open(io.BytesIO(render.render_frame(scene, settings.style, "looks"))).convert("RGB")


def main(settings_file: str | None = None, out: str = "preview-poster.png", seed: str | None = None):
    values = json.load(open(settings_file)) if settings_file else {}
    known = {f.name for f in fields(AppSettings)}
    number = int(seed) if seed else random.SystemRandom().randrange(1_000_000)
    sheet = Image.new("RGB", (CELL[0] * 5, (CELL[1] + 40) * 4), "white")
    draw = ImageDraw.Draw(sheet)
    for i, (label, picture) in enumerate(pictures({k: v for k, v in values.items() if k in known}, number)):
        x, y = i % 5 * CELL[0], i // 5 * (CELL[1] + 40)
        sheet.paste(picture.resize(CELL, Image.LANCZOS), (x, y + 40))
        draw.text((x + 8, y + 8), f"{i + 1}. {label}"[:52], fill="black", font_size=22)
    sheet.save(out, optimize=True)
    print(out, "seed", number)


if __name__ == "__main__":
    main(*sys.argv[1:])
