"""The layouts with boxes: what is in each box, and how it is drawn."""
import re
from datetime import timedelta

import pytest
from stub import NOW, make_snapshot
from test_app_render import LONG, THREE, boxes

from trainframe import artdata, render
from trainframe.model import SpecialTrain
from trainframe.render import art
from trainframe.render.styles import orange_side
from trainframe.service import Service
from trainframe.settings import AppSettings, SettingsError, Store, merge, public

SIZES = [(1200, 1600), (1920, 1080), (1080, 1920)]
DEFAULT = ["special", "station", "station", "station"]
MIXES = [("boxes4", DEFAULT), ("boxes3", DEFAULT), ("boxes4", ["facts"] * 4), ("boxes4", ["special"] * 4),
         ("boxes3", ["station", "facts", "special", "facts"]), ("boxes4", ["station", "facts", "station", "special"])]


def full_snapshot(n=6, **kw):
    snap = make_snapshot([(c, f"Going to {c}{i}", "SN", "377", [i + 1, i + 9, i + 20]) for c, _ in THREE for i in range(n)], THREE, **kw)
    snap.specials = [SpecialTrain(f"Steam {i}", NOW + timedelta(days=3 + i), "York", "steam", None, "s") for i in range(5)]
    return snap


def build(layout="boxes4", kinds=DEFAULT, snap=None, avoid=lambda k: "", now=NOW, **kw):
    return render.build_scene(snap or full_snapshot(), AppSettings(layout=layout, boxes=list(kinds), **kw), now, 80, avoid_fact=avoid)


def what(s):
    return ["special" if b.special else b.group.station if b.group else "facts" for b in s.boxes]


def test_classic_is_the_default_and_has_no_boxes():
    assert AppSettings().layout == "classic"
    s = render.build_scene(full_snapshot(), AppSettings(), NOW)
    assert s.boxes == [] and s.special and len(s.groups) == 3


def test_default_boxes_are_todays_picture():
    names = [n for _, n in THREE]
    assert what(build()) == ["special", *names]
    assert what(build("boxes3")) == ["special", *names[:2]]
    # these two settings are only for the classic layout
    assert what(build(show_special=False, show_list=False)) == ["special", *names]


def test_fewer_stations_give_train_facts():
    assert what(build(snap=make_snapshot())) == ["special", "London King's Cross", "London St Pancras", "facts"]
    assert what(build(snap=make_snapshot([], [("KGX", "London King's Cross")]))) == ["special", "London King's Cross", "facts", "facts"]


def test_selected_station():
    kings, pancras, euston = (n for _, n in THREE)
    assert what(build(kinds=["station:EUS", "station", "station:EUS", "station"])) == [euston, kings, euston, pancras]
    assert what(build(kinds=["station:ABC", "facts", "special", "station:STP"])) == [kings, "facts", "special", pancras]     # ABC is not selected now


def test_station_without_trains_says_so():
    s = build(kinds=["station:STP", *["facts"] * 3], snap=make_snapshot([("KGX", "X", "GR", "801", [5])]))
    assert what(s)[0] == "London St Pancras" and s.boxes[0].group.rows == []
    assert "No trains in the next 40 minutes" in orange_side.svg(s, 1200, 1600)


def test_special_boxes_show_different_trains():
    s = build(kinds=["special"] * 4)
    assert len({b.special.title for b in s.boxes}) == 4
    snap = make_snapshot()              # there is only one special train
    assert what(build(kinds=["special"] * 4, snap=snap)) == ["special", "facts", "facts", "facts"]


def test_fact_trains_are_different_from_all_others():
    for i in range(40):
        s = build(kinds=["facts", "special", "facts", "facts"], now=NOW + timedelta(minutes=15 * i))
        used = [b.train.subject for b in s.boxes if b.train] + [art.drawings()[s.art].subject]
        used += [artdata.subject(b.special.art) for b in s.boxes if b.special]
        assert len(set(used)) == 5
        for b in s.boxes:
            if b.train:
                assert b.train.name and b.train.fact and art.whole(b.train.art) and not b.train.art.startswith("bus-")


def test_service_keeps_the_boxes_in_a_slot_and_then_changes_them(tmp_path):
    clock = [NOW.replace(hour=9)]
    store = Store(tmp_path)
    store.update({"layout": "boxes4", "boxes": ["facts", "special", "special", "facts"]})
    seen = []
    for i in range(12):
        clock[0] = NOW.replace(hour=9) + timedelta(minutes=15 * i)
        tags = []
        for minute in (0, 6):           # also after a restart
            clock[0] += timedelta(minutes=minute)
            app = Service(store, lambda s, n: full_snapshot(), lambda: clock[0])
            tags.append(app.frame()[0])
        assert tags[0] == tags[1]
        s = app.scene(store.get())
        seen.append(({b.train.art for b in s.boxes if b.train}, s.boxes[1].special.title))
    for (trains, special), (next_trains, next_special) in zip(seen, seen[1:]):
        assert not trains & next_trains and special != next_special


def test_specials_are_read_for_a_box_when_the_classic_setting_is_off(tmp_path):
    asked = []
    store = Store(tmp_path)
    app = Service(store, lambda s, n: asked.append(s.show_special) or full_snapshot(), lambda: NOW)
    store.update({"show_special": False, "layout": "classic"})
    app.scene(store.get())
    store.update({"layout": "boxes3"})
    app.scene(store.get())
    assert asked == [False, True]


def test_settings(tmp_path):
    good = ["special", "facts", "station", "station:940GZZCRXXX"]
    store = Store(tmp_path)
    store.update({"layout": "boxes3", "boxes": good})
    again = Store(tmp_path).get()
    assert (again.layout, again.boxes) == ("boxes3", good) and public(again)["boxes"] == good
    for bad in ({"layout": "grid"}, {"boxes": good[:3]}, {"boxes": "facts"}, {"boxes": [*good[:3], "station:x"]},
                {"boxes": [*good[:3], None]}, {"boxes": [*good[:3], "story"]}):
        with pytest.raises(SettingsError):
            merge(AppSettings(), bad)


@pytest.mark.parametrize("size", SIZES)
@pytest.mark.parametrize("layout,kinds", MIXES)
@pytest.mark.parametrize("case", ["normal", "long", "many", "error"])
@pytest.mark.parametrize("margin", [20, 100, 180])
def test_text_fits_and_does_not_overlap(size, layout, kinds, case, margin, monkeypatch):
    snap = {"normal": lambda: make_snapshot(), "many": lambda: full_snapshot(9), "error": lambda: make_snapshot([], error="x"),
            "long": lambda: make_snapshot([(c, LONG, "TL", "700", range(1, 12)) for c in ("AAA", "BBB", "CCC")],
                                          [("AAA", LONG), ("BBB", LONG + " B"), ("CCC", LONG + " C")],
                                          special=SpecialTrain(LONG * 2, NOW + timedelta(days=9), LONG, "steam", True, "s"))}[case]()
    s = build(layout, kinds, snap, frame_margin=margin)
    longest = max((f["text"] for v in artdata.facts().values() for k in ("facts", "fun") for f in v.get(k, [])), key=len)
    longest = max([longest, *(t for t, _ in render.scene.general_facts())], key=len)
    s.fact = longest
    for b in s.boxes:
        if b.train:
            b.train.fact = longest
        if b.special and b.special.fact:
            b.special.fact = longest
    w, h = size
    svg = orange_side.svg(s, w, h)
    tall = h > w
    side, top = (round(margin * .7), margin) if tall else (0, 0)
    found = boxes(svg)
    for x0, x1, y, z, t in found:
        assert x0 >= side - 1 and x1 <= w - side + 1 and y - z * .73 >= top - .5 and y + z * .22 <= h - top + .5, t
    for i, p in enumerate(found):
        for q in found[i + 1:]:
            over_x = min(p[1], q[1]) - max(p[0], q[0])
            over_y = min(p[2], q[2]) - max(p[2] - p[3] * .73, q[2] - q[3] * .73)
            assert over_x <= 1 or over_y <= 1, (p[4], q[4])
    # The boxes do not touch each other or the footer, and each text is in one box or in none.
    cards = [tuple(map(float, m)) for m in re.findall(
        r'<rect x="(\d+\.\d)" y="([\d.]+)" width="([\d.]+)" height="([\d.]+)" rx="18"', svg)]      # "70.0": not a part of a drawing
    assert len(cards) == len(s.boxes) == int(layout[-1])
    foot = max(y for *_, y, _, _ in found)
    for i, (x, y, cw, ch) in enumerate(cards):
        assert y + ch <= foot - 21 * .74
        for x2, y2, w2, h2 in cards[i + 1:]:
            assert min(x + cw, x2 + w2) <= max(x, x2) or min(y + ch, y2 + h2) <= max(y, y2) - 8
        for x0, x1, base, z, t in found:
            if min(x1, x + cw) - max(x0, x) > 1 and min(base, y + ch) - max(base - z * .73, y) > 1:
                assert x0 >= x and x1 <= x + cw + 1 and base - z * .75 >= y and base + z * .2 <= y + ch, t
    scale = float(re.search(r'scale\(([\d.]+)\)"><path d="M30,389', svg)[1])
    assert scale >= (.7 if not tall or margin <= 100 and case in ("normal", "many") else .3)      # the train stays large


def test_dropped_destinations_are_counted():
    svg = orange_side.svg(build(snap=full_snapshot(5)), 1200, 1600)
    assert svg.count("+3 more") == 3 and "Going to KGX0" in svg


def test_preview_and_choices(tmp_path):
    from test_app_server import App
    a = App(tmp_path)
    try:
        import json
        assert json.loads(a.ask(a.settings, "GET", "/api/settings")[2])["choices"]["layouts"] == {"classic": 0, "boxes1": 1, "boxes2": 2, "boxes3": 3, "boxes4": 4}
        shots = {a.post("/api/preview", {"settings": {"layout": k}, "kind": "frame"})[2] for k in ("classic", "boxes3", "boxes4")}
        assert len(shots) == 3 and all(x[:4] == b"\x89PNG" for x in shots)
        assert a.post("/api/preview", {"settings": {"layout": "x"}})[0] == 400
    finally:
        a.pictures.shutdown()
        a.settings.shutdown()


def test_train_and_special_boxes_have_a_fact():
    s = render.build_scene(make_snapshot(), AppSettings(layout="boxes3", boxes=["special", "facts", "station"]), NOW)
    assert s.boxes[0].special.fact and s.boxes[1].train.fact
    assert render.render_frame(s, "orange_side")


def pictures(svg):
    """(x, width) of each picture box, and (left end, right end) of the train in it."""
    out = []
    for m in re.finditer(r'<clipPath id="box\d+"><rect x="([\d.]+)" y="([\d.]+)" width="([\d.]+)" height="([\d.]+)" rx="12"/></clipPath>'
                         r'<g clip-path="[^"]*"><g transform="translate\(([\d.-]+),([\d.-]+)\) scale\(([\d.]+)\)">', svg):
        out.append(tuple(map(float, m.groups())))
    return out


@pytest.mark.parametrize("size", SIZES)
@pytest.mark.parametrize("layout", ["boxes3", "boxes4"])
def test_each_train_is_complete_in_its_box(size, layout):
    """Each drawing: nothing is cut off, the picture is used well, and the texts are complete."""
    s = build(layout, ["facts"] * 4)
    folders = art.all_trains()
    n = len(s.boxes)
    for i in range(0, len(folders), n):
        for b, folder in zip(s.boxes, folders[i:i + n]):
            b.train.art = folder
        svg = orange_side.svg(s, *size)
        found = pictures(svg)
        assert len(found) == n
        for (bx, by, bw, bh, x, y, scale), folder in zip(found, folders[i:i + n]):
            t = art.whole(folder)
            _, best, cars, _ = orange_side._fit_train(folder, bw, bh)
            long, top = t.length(cars) * scale, y + t.top * scale
            assert abs(best - scale) < .001
            assert x >= bx + 10 and x + long <= bx + bw - 10 and top >= by and y + 396 * scale <= by + bh, folder
            assert long >= bw * .55 or t.top * -scale + 396 * scale >= bh * .7, folder


def test_only_coaches_are_repeated():
    engine = art.whole("tornado")
    assert engine.most > 1 and not engine.back
    for folder in ("bus-routemaster", "rail-crane", "tamper", "dlr-b07"):
        assert art.whole(folder).most == 0 and not art.whole(folder).back
    assert art.side_view("tornado", 2).count("url(#w") == 5 and art.side_view("bus-routemaster", 0).count("url(#w") == 1


def test_drawing_with_no_entry_is_used_as_it_is(monkeypatch):
    monkeypatch.setattr(artdata, "whole", dict)
    art.whole.cache_clear()
    try:
        t = art.whole("tamper")
        assert t.most == 0 and abs(t.front[0]) < 20 and abs(t.front[1] - 3040) < 30 and abs(t.top - 2) < 40
    finally:
        art.whole.cache_clear()
