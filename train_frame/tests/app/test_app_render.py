import gzip
import html
import importlib.util
import io
import json
import re
from datetime import timedelta, timezone

import numpy as np
import pytest
from PIL import Image
from stub import NOW, make_snapshot

from trainframe import render
from trainframe.model import SpecialTrain
from trainframe.render import art, palette, raster, text
from trainframe.render.styles import orange_side
from trainframe.settings import AppSettings

LONG = "Llanfairpwllgwyngyllgogerychwyrndrobwllllantysiliogogogoch & International Airport"
THREE = [("KGX", "London King's Cross"), ("STP", "London St Pancras"), ("EUS", "London Euston")]


def scene(snap=None, settings=None, **kw):
    return render.build_scene(snap or make_snapshot(), settings or AppSettings(), kw.pop("now", NOW), **kw)


def test_frame_png_is_shown_without_firmware_dither():
    im = Image.open(io.BytesIO(render.render_frame(scene(), "orange_side")))
    assert im.size == (1200, 1600) and not im.info.get("interlace")
    assert {c for _, c in im.convert("RGB").getcolors()} <= set(palette.PANEL)


def test_epdgz_has_the_same_pixels_as_png():
    s = scene()
    raw = np.frombuffer(gzip.decompress(render.render_frame(s, "x", "epdgz")), np.uint8).reshape(1600, 600)
    png = np.asarray(Image.open(io.BytesIO(render.render_frame(s, "x"))))
    codes = np.array(palette.EPD_CODES)[png]
    assert (raw >> 4 == codes[:, ::2]).all() and (raw & 15 == codes[:, 1::2]).all()


@pytest.mark.parametrize("bg", list(orange_side.BACKGROUNDS))
def test_solid_backgrounds_have_one_colour(bg):
    svg = orange_side.svg(scene(settings=AppSettings(background=bg), force_art="377"), 1200, 1600)
    whole = 'height="1600" viewBox="0 0 1200 1600"'
    assert whole in svg
    top = raster.six_colour(svg.replace(whole, 'height="30" viewBox="0 0 1200 30"', 1), 1200, 30, orange_side.INKS)
    n = len(np.unique(top))
    assert n == (2 if bg == "orange" else 1)


@pytest.mark.parametrize("size", list(render.SCREENS))
def test_screen_sizes(size):
    assert Image.open(io.BytesIO(render.render_screen(scene(), "orange_side", *size))).size == size


def test_art_folder_has_all_local_trains():
    assert {"378", "377", "375", "376", "465", "700", "steam", "pullman"} <= set(art.drawings())


@pytest.mark.parametrize("key", list(art.drawings()))
def test_all_drawings_use_only_inks(key):
    svg = orange_side.svg(scene(force_art=key), 1200, 1600)
    assert set(re.findall(r"#[0-9a-f]{6}", svg)) <= {v[0] for v in orange_side.INKS.values()}
    ids = re.findall(r'id="([^"]+)"', svg)
    assert len(ids) == len(set(ids))
    assert set(re.findall(r"url\(#([^)]+)\)", svg)) <= set(ids)
    assert raster.svg_to_png(svg, 150, 200)[:4] == b"\x89PNG"
    assert raster.svg_to_png(orange_side.svg(scene(force_art=key), 1920, 1080), 192, 108)[:4] == b"\x89PNG"


def test_inks_are_the_same_as_in_the_art_folder():
    spec = importlib.util.spec_from_file_location("trainart", art.ART_DIR / "trainart.py")
    ta = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ta)
    names = {ta.K: palette.K, ta.W: palette.W, ta.Y: palette.Y, ta.R: palette.R, ta.B: palette.B, ta.G: palette.G}
    theirs = {k: (h, [[names[c] for c in row] for row in t]) for k, (h, t) in ta.INKS.items()}
    assert theirs == orange_side.INKS


def test_no_art_folder_gives_a_simple_train(monkeypatch):
    monkeypatch.setattr(art, "drawings", lambda: {})
    s = scene()
    assert s.art == "700"
    assert render.render_screen(s, "orange_side", 1920, 1080)[:4] == b"\x89PNG"


def test_class_to_drawing():
    k = art.key_for
    assert k("376", "SE") == "376" and k("466", "SE") == "465" and k("999", "TL") == "700" and k(None, "??") == "plain"


def boxes(svg):
    """Text boxes of the layout (not of the drawings): x0, x1, baseline, size, text."""
    out = []
    for m in re.finditer(r'<text x="([\d.-]+)" y="([\d.-]+)" font-family="TeX Gyre Heros[^"]*" font-weight="(\w+)" font-size="([\d.]+)"([^>]*)>([^<]*)<', svg):
        if 'text-anchor="middle"' in m[5] and "Helvetica" in m[0]:
            continue                                        # a number that is part of a drawing
        x, y, size = float(m[1]), float(m[2]), float(m[4])
        sp = re.search(r'letter-spacing="([\d.-]+)"', m[5])
        t = html.unescape(m[6])
        side = re.search(r'text-anchor="(\w+)"', m[5])
        w = text.width(t, size, m[3] == "bold") + (float(sp[1]) * len(t) if sp else 0)
        x0 = x - {"start": 0, "middle": w / 2, "end": w}[side[1] if side else "start"]
        out.append((x0, x0 + w, y, size, t))
    return out


SIZES = [(1200, 1600), (1920, 1080), (1080, 1920), (1600, 1200), (1200, 720), (1280, 720), (750, 1250), (720, 1280)]


@pytest.mark.parametrize("size", SIZES)
@pytest.mark.parametrize("case", ["normal", "long", "many", "nolist", "nospecial", "error"])
def test_text_stays_in_the_picture_and_does_not_overlap(size, case):
    settings, snap = AppSettings(), make_snapshot()
    longest = max((f["text"] for v in art._trainart().load_facts().values() for k in ("facts", "fun") for f in v.get(k, [])), key=len)
    if case == "long":
        snap = make_snapshot([("AAA", LONG, "TL", "700", range(1, 12)), ("BBB", LONG, "XX", None, [3])],
                             [("AAA", LONG), ("BBB", "London St Pancras International")],
                             special=SpecialTrain(LONG * 2, NOW + timedelta(days=9), LONG, "steam", True, "s"))
    elif case == "many":
        snap = make_snapshot([(c, f"Destination {c}{i}", "SN", "377", [i + 1, i + 9, i + 20]) for c, _ in THREE for i in range(9)], THREE)
    elif case == "nolist":
        settings.show_list = False
    elif case == "nospecial":
        snap.special = None
    elif case == "error":
        snap = make_snapshot([], error="x")
    w, h = size
    sc = scene(snap, settings, battery=9)
    sc.fact = longest
    b = boxes(orange_side.svg(sc, w, h))
    assert len(b) > 5 and " ".join(t for *_, t in b).count(longest.split()[0])
    for x0, x1, y, s, t in b:
        assert x0 >= 0 and x1 <= w + .5 and y - s * .75 >= 0 and y + s * .2 <= h, t
    for i, p in enumerate(b):
        for q in b[i + 1:]:
            over_x = min(p[1], q[1]) - max(p[0], q[0])
            over_y = min(p[2], q[2]) - max(p[2] - p[3] * .73, q[2] - q[3] * .73)
            assert over_x <= 1 or over_y <= 1, (p[4], q[4])


@pytest.mark.parametrize("size", [(1200, 1600), (1920, 1080), (1080, 1920)])
def test_three_stations_with_four_destinations_fit(size):
    sides = ("North", "South", "East", "West")
    rows = [(c, f"{d} {c}", "LO", "378", [i + 1, i + 16, i + 31]) for c, _ in THREE for i, d in enumerate(sides)]
    words = {t for *_, t in boxes(orange_side.svg(scene(make_snapshot(rows, THREE)), *size))}
    assert {f"{d} {c}" for c, _ in THREE for d in sides} <= words


def test_never_more_than_six_stations():
    st = [(c * 3, f"Station {c}") for c in "ABCDEFGH"]
    snap = make_snapshot([(c, "X", "LO", "378", [36 - 4 * i]) for i, (c, _) in enumerate(st)], st)
    s = scene(snap, AppSettings())
    assert [g.station for g in s.groups] == [f"Station {c}" for c in "ABCDEF"]
    assert s.title == "Station F"               # G and H have earlier trains, but they are not shown


def test_window_and_count_modes():
    rows = [("KGX", "A", "LO", "378", [5, 20, 39, 41, 60])]
    assert [t.text for t in scene(make_snapshot(rows)).groups[0].rows[0].times] == ["15:05", "15:20", "15:39"]
    s = scene(make_snapshot(rows), AppSettings(list_mode="count", per_direction=4))
    assert len(s.groups[0].rows[0].times) == 4


def test_next_train_ignores_cancelled_and_past_trains():
    snap = make_snapshot([("KGX", "Gone", "LO", "378", [-3]), ("KGX", "Off", "LO", "378", [2]), ("STP", "Bedford", "TL", "700", [9])])
    snap.departures[1].cancelled = True
    s = scene(snap)
    assert s.title == "London St Pancras" and "15:09 to Bedford" in s.subtitle and s.art == "700"
    assert s.groups[0].rows[0].times[0].cancelled


def test_rotate_shows_each_type():
    st = AppSettings(big_picture="rotate")
    snap = make_snapshot([("KGX", "A", "LO", "378", range(0, 300, 5)), ("STP", "B", "SE", "375/376", range(0, 300, 5))])
    assert {scene(snap, st, now=NOW + timedelta(minutes=15 * i)).art for i in range(4)} == {"378", "375"}


def test_unknown_class_has_no_class_name():
    s = scene(make_snapshot([("KGX", "A", "SE", None, [5])]))
    assert s.art == "465" and s.caption == "Southeastern"


def test_times_with_a_zone_are_shown_in_london_time():
    snap = make_snapshot([("KGX", "A", "LO", "378", [5])])
    summer = (NOW.replace(month=7) + timedelta(minutes=5)).replace(tzinfo=timezone.utc)
    snap.departures[0].scheduled = snap.departures[0].expected = summer
    assert "16:05" in scene(snap, now=NOW.replace(month=7, tzinfo=timezone.utc)).subtitle


def test_fact_is_for_the_real_class_only():
    facts = art._trainart().load_facts()
    s = scene(make_snapshot([("STP", "A", "SE", "465", [5])]))
    assert s.caption == "Class 465 Networker" and s.fact_key == "general"
    s = scene(make_snapshot([("STP", "A", "SE", "466", [5])]))      # it uses the drawing of the 465
    assert (s.art, s.caption) == ("465", "Class 466")
    s = scene(make_snapshot([("STP", "A", "SE", "707", [5])]))      # it has its own drawing
    assert s.art == "707" and s.caption.startswith("Class 707")


def test_fact_is_stable_in_a_refresh_slot_and_then_changes():
    a, b, c = (scene(now=NOW + timedelta(minutes=m), force_art="378").fact for m in (0, 8, 14))
    assert a == b == c
    assert len({scene(now=NOW + timedelta(minutes=15 * i), force_art="378").fact for i in range(30)}) > 4


@pytest.mark.parametrize("content", [None, "{broken", "{}", '{"700": {}}'])
def test_facts_file_is_absent_or_bad(tmp_path, monkeypatch, content):
    ta = art._trainart()

    def load():
        if content is None:
            raise FileNotFoundError
        return json.loads(content)
    monkeypatch.setattr(ta, "load_facts", load)
    s = scene()
    assert s.caption == "Class 700"
    assert "Class 700" in orange_side.svg(s, 1200, 1600)


def test_no_trainart_module_still_shows_the_name(monkeypatch):
    monkeypatch.setattr(art, "_trainart", lambda: None)
    assert ">Class 700<" in orange_side.svg(scene(), 1920, 1080)


def test_error_text_is_not_on_the_picture():
    svg = orange_side.svg(scene(make_snapshot([], error="HTTP 401 for key SECRET at N1 9AL")), 1200, 1600)
    assert "SECRET" not in svg and "N1 9AL" not in svg and "not available" in svg


def test_partial_error_does_not_say_that_times_are_missing():
    assert "not available" not in scene(make_snapshot(error="specials failed")).note


def test_past_special_is_not_shown():
    snap = make_snapshot(special=SpecialTrain("Old", NOW - timedelta(days=1), "X", "steam", None, "s"))
    assert scene(snap).special is None
    assert scene(settings=AppSettings(show_special=False)).special is None


def test_fingerprint_ignores_time_and_battery_level():
    a, b = make_snapshot(), make_snapshot()
    b.generated = NOW + timedelta(minutes=1)
    assert scene(a, battery=80).fingerprint() == scene(b, battery=79).fingerprint()
    assert scene(a, battery=80).fingerprint() != scene(a, battery=10).fingerprint()
    b.departures[0].cancelled = True
    assert scene(a).fingerprint() != scene(b).fingerprint()


def test_every_drawing_has_a_small_icon():
    for key, d in art.drawings().items():
        assert d.icon, key
        assert set(re.findall(r"#[0-9a-f]{6}\b", d.icon)) <= set(orange_side.C.values()), key


def test_icon_fallback():
    k = art.key_for
    assert (k(None, "VT"), k(None, "NT"), k(None, "ES"), k("802", "GW")) == ("390", "195", "374", "800")
    assert art.icon("no such train") is None
    c = orange_side.Canvas(1200, 1600, scene())
    c.icon("no such train", 10.4, 20.6)
    assert "translate(10,21)" in c.o[-1] and "circle" in c.o[-1]


def test_list_icons_are_real_size_at_whole_pixels():
    svg = orange_side.svg(scene(), 1200, 1600)
    assert re.search(r'<g transform="translate\(\d+,\d+\) scale\(1\)">', svg)


@pytest.mark.parametrize("key", ["clan-line", "british-pullman", "flying-scotsman", "tornado", "jacobite",
                                 "lakeside-42073", "ravenglass-river-irt"])
def test_special_box_has_the_detailed_train(key):
    sc = scene()
    sc.special.art = key
    for size in [(1200, 1600), (1920, 1080), (1080, 1920)]:
        assert len(re.findall(r'<g clip-path="url\(#box\d+\)">', orange_side.svg(sc, *size))) == 1
    assert art.for_special(key) == key and art.whole(art.for_special("no such train"))


@pytest.mark.parametrize("margin", [40, 100, 150])
@pytest.mark.parametrize("size", [(1200, 1600), (1080, 1920)])
@pytest.mark.parametrize("case", ["normal", "long", "many"])
def test_text_is_inside_the_safe_area(margin, size, case):
    snap = make_snapshot()
    if case == "long":
        snap = make_snapshot([("AAA", LONG, "TL", "700", range(1, 12))], [("AAA", LONG)],
                             special=SpecialTrain(LONG * 2, NOW + timedelta(days=9), LONG, "steam", True, "s"))
    elif case == "many":
        snap = make_snapshot([(c, f"Going to {c}{i}", "SN", "377", [i + 1, i + 9]) for c, _ in THREE for i in range(6)], THREE)
    w, h = size
    side = round(margin * .7)
    b = boxes(orange_side.svg(scene(snap, AppSettings(frame_margin=margin), battery=9), w, h))
    assert len(b) > 5
    for x0, x1, y, s, t in b:
        assert x0 >= side - 1 and x1 <= w - side + 1 and y - s * .73 >= margin - .5 and y + s * .22 <= h - margin + .5, t


@pytest.mark.parametrize("key", ["378", "steam", "pullman", "374"])
def test_only_background_and_the_train_end_are_in_the_margin(key):
    im = np.asarray(Image.open(io.BytesIO(render.render_frame(
        scene(settings=AppSettings(background="blue"), force_art=key), "x"))).convert("RGB"))
    empty = (im == np.array(palette.PANEL[palette.B])).all(2)
    assert empty[:80].all() and empty[-100:].all() and empty[:, :70].all()     # a tall train can go a little into the top
    used = np.flatnonzero(~empty[:, -70:].all(1))       # the train goes off the right side, in one group of rows
    assert used.min() >= 80 and used.max() < 900          # the train is at the top, as on the frame


def test_margin_setting():
    from trainframe.settings import SettingsError, merge
    assert AppSettings().frame_margin == 100 and merge(AppSettings(), {"frame_margin": "60"}).frame_margin == 60
    with pytest.raises(SettingsError):
        merge(AppSettings(), {"frame_margin": 500})


@pytest.mark.parametrize("margin", [20, 100, 180])
def test_large_margin_and_full_list_keep_a_train(margin):
    snap = make_snapshot([(c, f"Going to {c}{i}", "SN", "377", [i + 1]) for c, _ in THREE for i in range(6)],
                         [("KGX", "London St Pancras International"), *THREE[1:]])
    svg = orange_side.svg(scene(snap, AppSettings(frame_margin=margin)), 1200, 1600)
    x, y, s = map(float, re.search(r'<g transform="translate\(([\d.]+),([\d.]+)\) scale\(([\d.]+)\)"><path d="M30,389', svg).groups())
    assert s >= .3 and y >= margin


def test_lner_train_has_its_own_drawing_and_facts():
    s = scene(make_snapshot([("KGX", "Edinburgh", "GR", "801", [5])]))
    assert (s.art, s.caption) == ("801", "Class 801 Azuma") and s.fact
    assert art.key_for(None, "GR") == art.key_for("800", "GR") == "801"


def test_a_box_with_my_stations_in_rows():
    st = [("KGX", "London King's Cross"), ("STP", "London St Pancras")]
    snap = make_snapshot([(c, f"To {c}", "LO", "378", [5]) for c, _ in st], st)
    s = scene(snap, AppSettings(layout="boxes3", boxes=["stations", "facts", "special", "facts"]))
    assert [g.station for g in s.boxes[0].groups] == ["London King's Cross", "London St Pancras"]
    words = {t for *_, t in boxes(orange_side.svg(s, 1200, 1600))}
    assert {"King's Cross", "St Pancras", "To KGX", "To STP"} <= words
    s = scene(snap, AppSettings(layout="boxes3", boxes=["station:KGX", "stations", "facts", "facts"]))
    assert [g.station for g in s.boxes[1].groups] == ["London St Pancras"]      # no station two times


def test_a_box_with_selected_stations_and_one_or_two_boxes():
    st = [("KGX", "London King's Cross"), ("STP", "London St Pancras"), ("EUS", "London Euston")]
    snap = make_snapshot([(c, f"To {c}", "LO", "378", [5]) for c, _ in st], st)
    s = scene(snap, AppSettings(layout="boxes2", boxes=["stations:KGX,EUS", "stations", "facts", "facts"]))
    assert [[g.station for g in b.groups] for b in s.boxes] == [["London King's Cross", "London Euston"], ["London St Pancras"]]
    one = scene(snap, AppSettings(layout="boxes1", boxes=["stations:KGX,STP", "facts", "facts", "facts"]))
    assert len(one.boxes) == 1 and orange_side.svg(one, 1200, 1600) and orange_side.svg(one, 1600, 1200)


def test_a_chosen_train_has_the_same_words_layout():
    chosen = scene(force_art="378")
    assert chosen.sentence.startswith(("Next stop:", "Going to", "Here comes"))
    assert "378" in chosen.sentence


def test_the_preview_offers_one_train_of_each_type():
    from trainframe import categories
    offered = categories.examples(render.art.all_trains())
    kinds = [categories.category(folder) for folder, _ in offered]
    assert len(kinds) == len(set(kinds)) and {"local", "work", "freight", "steam"} <= set(kinds)
    for folder, _ in offered:           # each one makes a picture, also freight and work trains
        chosen = scene(force_art=folder)
        assert render.art.drawing(folder) and chosen.sentence
        assert raster.svg_to_png(orange_side.svg(chosen, 1200, 1600), 300, 400)[:4] == b"\x89PNG"
