"""python3 -m tools.preview_poster [settings.json] [out.png]: 20 frame pictures on one sheet, to check a new version.

Every picture has the same (invented) time. The large train changes from picture to picture, and with it the facts
in the boxes. Uses no network. Give your own settings.json (from /data of the app) to see your own stations and boxes.
"""
import io
import json
import sys
from dataclasses import fields
from datetime import datetime, timedelta

from PIL import Image, ImageDraw

from trainframe import render
from trainframe.data import get_snapshot
from trainframe.render import art
from trainframe.settings import AppSettings

SHOW = ["class377-southern", "class378-overground", "class700-thameslink", "class465-southeastern", "tram-cr4000",
        "bus-routemaster", "class390-avanti", "class373-eurostar", "lner-class801", "class195-northern",
        "british-pullman", "clan-line", "flying-scotsman", "tornado", "freight-class66", "freight-class68",
        "freight-class99", "leaf-train", "measurement-train", "ballast-cleaner"]
NOW = datetime(2027, 2, 3, 15, 0)
CELL = (600, 800)


def pictures(settings: AppSettings):
    """(name, picture as the frame shows it) for each train in SHOW."""
    facts: dict[str, str] = {}                  # the last fact of each set, so that it does not come two times
    for number, key in enumerate(SHOW):
        now = NOW + timedelta(days=number)      # the same clock times, but other facts and special trains
        scene = render.build_scene(get_snapshot(settings, now), settings, now, 80, force_art=key, avoid_fact=facts.get)
        facts.update(scene.shown())
        yield key, Image.open(io.BytesIO(render.render_frame(scene, settings.style, "looks"))).convert("RGB")


def main(settings_file: str | None = None, out: str = "preview-poster.png"):
    values = json.load(open(settings_file)) if settings_file else {"layout": "boxes4"}
    known = {f.name for f in fields(AppSettings)}
    settings = AppSettings(**{**{k: v for k, v in values.items() if k in known}, "demo": True})
    sheet = Image.new("RGB", (CELL[0] * 5, (CELL[1] + 40) * 4), "white")
    draw = ImageDraw.Draw(sheet)
    for number, (key, picture) in enumerate(pictures(settings)):
        x, y = number % 5 * CELL[0], number // 5 * (CELL[1] + 40)
        sheet.paste(picture.resize(CELL, Image.LANCZOS), (x, y + 40))
        draw.text((x + 12, y + 8), f"{number + 1}. {key}", fill="black", font_size=26)
    sheet.save(out, optimize=True)
    print(out)


if __name__ == "__main__":
    main(*sys.argv[1:])
