"""Words that each person can read: contrast, "late" and "cancelled", the line of stops, and the first settings."""
import json
import re
from datetime import timedelta

import pytest
from stub import NOW, make_snapshot
from test_app_render import SIZES, boxes

from trainframe import render
from trainframe.render import art
from trainframe.render.styles import orange_side
from trainframe.render.styles.orange_side import inks
from trainframe.service import Service
from trainframe.settings import AppSettings, Store

STOPS = ["Stevenage", "Peterborough", "Grantham", "Newark Northgate", "Doncaster", "Berwick-upon-Tweed", "Leeds"]


def snapshot(stops=STOPS, late=0, cancelled=False):
    snap = make_snapshot([("KGX", "Leeds", "GR", "801", [5, 35]), ("STP", "Bedford", "TL", "700", [9])])
    snap.departures[0].stops = stops
    for d in snap.departures[:1]:
        d.expected = d.scheduled + timedelta(minutes=late)
    snap.departures[1].cancelled = cancelled
    return snap


def scene(snap=None, layout="boxes2", kinds=("stations", "special", "facts", "facts"), **kw):
    return render.build_scene(snap or snapshot(), AppSettings(layout=layout, boxes=list(kinds)), NOW, 80, **kw)


# --- contrast ---

@pytest.mark.parametrize("folder", art.all_trains())
def test_the_words_are_clear_on_the_background_of_each_drawing(folder):
    s = scene()
    s.background, s.art = "train", folder
    c = orange_side.Canvas(1200, 1600, s)
    assert inks.contrast(c.bg, c.fg) >= 3, f"{folder}: {c.fg} on {c.bg}"
    if c.bg in ("CREAM", "IVORY", "PASTEL", "PALE", "WHITE", "YELLOW", "ROOF"):
        assert inks.contrast(c.bg, c.fg) >= 4.5, f"{folder}: {c.fg} on {c.bg}"


@pytest.mark.parametrize("background", list(orange_side.BACKGROUNDS))
def test_the_words_are_clear_on_each_background(background):
    s = scene()
    s.background, s.art = background, "no such train"
    c = orange_side.Canvas(1200, 1600, s)
    assert inks.contrast(c.bg, c.fg) >= 3


def test_the_words_in_the_boxes_are_clear():
    for back, words in (("WHITE", "INK"), ("WHITE", "RED"), ("INK", "WHITE"), ("INK", "YELLOW"), ("NAVY", "WHITE"), ("NAVY", "YELLOW")):
        assert inks.contrast(back, words) >= 4.5


def test_a_bad_ink_is_replaced_and_a_good_one_stays():
    assert inks.readable("CREAM", "WHITE") == "INK" and inks.readable("PASTEL", "PLUM") == "INK"
    assert inks.readable("BLUE", "YELLOW") == "YELLOW" and inks.readable("ORANGE", "WHITE") == "WHITE"


@pytest.mark.parametrize("size", [(1200, 1600), (1200, 720)])
def test_words_on_dots_are_bold(size):
    svg = orange_side.svg(scene(force_art="700"), *size)
    c = orange_side.Canvas(*size, scene(force_art="700"))
    assert c.dots

    fact = scene(force_art="700").fact.split()[0]
    assert re.search(rf'font-weight="bold"[^>]*>[^<]*{re.escape(fact)}', svg)


# --- the large words ---

def test_the_headline_is_the_end_of_the_line():
    assert scene().sentence.startswith("Off to Leeds!\n15:05 from")
    assert scene(avoid_fact=lambda k: "801" if k == "big" else None).sentence.startswith("Going to Bedford!")
    assert "Next stop" not in scene().sentence


# --- late and cancelled ---

def test_late_and_cancelled_are_words():
    s = scene(snapshot(late=2, cancelled=True))
    assert "15:07 (late) from" in s.sentence and "15:07 (late)" in s.subtitle
    for size in SIZES:
        for kinds in ("stations", "station:KGX"):
            words = [t for *_, t in boxes(orange_side.svg(scene(snapshot(late=2, cancelled=True), kinds=(kinds, *["facts"] * 3)), *size))]
            assert "late" in words, (size, kinds)
    words = [t for *_, t in boxes(orange_side.svg(scene(snapshot(late=2, cancelled=True), kinds=("station:KGX", *["facts"] * 3)), 1200, 1600))]
    assert "cancelled" in words
    s = scene(snapshot())
    assert "late" not in s.sentence and "late" not in [t for *_, t in boxes(orange_side.svg(s, 1200, 1600))]


def test_delayed_with_no_time_is_late():
    snap = snapshot()
    snap.departures[0].expected = None
    assert scene(snap).boxes[0].groups[0].rows[0].times[0].word == "late"


def test_no_time_is_lost_with_the_words():
    t = render.scene.Time
    times = [t("15:00", True), t("15:01", cancelled=True), t("15:02"), t("15:03", True), t("15:04")]
    assert [x for line in orange_side._pack(times, 3) for x in line] == times
    for slots in range(1, 7):
        shown, more = orange_side._shown(times, slots)
        assert shown and len(shown) + more == len(times)


def crossing(svg, w, h):
    b = boxes(svg)
    for x0, x1, y, s, t in b:
        assert x0 >= 0 and x1 <= w + .5 and y + s * .2 <= h, t
    for i, p in enumerate(b):
        for q in b[i + 1:]:
            over_x = min(p[1], q[1]) - max(p[0], q[0])
            over_y = min(p[2], q[2]) - max(p[2] - p[3] * .73, q[2] - q[3] * .73)
            assert over_x <= 1 or over_y <= 1, (p[4], q[4])


@pytest.mark.parametrize("size", SIZES)
@pytest.mark.parametrize("layout", ["classic", "boxes1", "boxes2", "boxes3", "boxes4"])
@pytest.mark.parametrize("stops", [["Leeds"], STOPS, [f"Llanfairpwllgwyngyll {i}" for i in range(38)] + ["Leeds"]])
def test_the_line_of_stops_fits(size, layout, stops):
    snap = snapshot(stops, late=7, cancelled=True)
    for d in snap.departures:
        d.expected = d.scheduled + timedelta(minutes=7)
    s = scene(snap, layout)
    assert s.stops == ["London King's Cross", *stops]
    svg = orange_side.svg(s, *size)
    crossing(svg, *size)
    if "Llan" not in stops[0] and "King's Cross" in [t for *_, t in boxes(svg)] and layout == "classic":
        assert "Leeds" in [t for *_, t in boxes(svg)]


@pytest.mark.parametrize("size", [(1200, 1600), (1920, 1080), (1080, 1920), (1600, 1200)])
def test_the_line_shows_in_the_usual_layout(size):
    svg = orange_side.svg(scene(), *size)
    assert svg.count('r="17.0"') == 1 and 1 <= svg.count('r="13.0"') <= 4
    assert svg.count('r="17.0"') + svg.count('r="13.0"') + svg.count('r="7.0"') == len(STOPS) + 1        # a dot for each stop


def test_no_line_if_the_stops_are_not_known():
    s = scene(snapshot(None))
    assert s.stops == [] and 'r="17.0"' not in orange_side.svg(s, 1200, 1600)


def test_short_names():
    assert [orange_side.short_name(n) for n in ("London St Pancras International", "London Bridge", "London Victoria", "York")] == [
        "St Pancras", "London Bridge", "Victoria", "York"]


def test_the_app_asks_one_time_for_the_stops_of_the_large_train_only(tmp_path):
    asked = []
    snap = snapshot(None)
    for d in snap.departures:
        d.ref = "rtt:x"

    def stops(settings, d):
        asked.append(d.destination)
        return ["Leeds"]
    app = Service(Store(tmp_path), lambda s, n: snap, lambda: NOW, stops)
    first = app.frame()[0]
    assert app.frame()[0] == first and asked == ["Leeds"]
    assert app.scene(app.store.get()).stops == ["London King's Cross", "Leeds"]


def test_an_error_with_the_stops_does_not_stop_the_picture(tmp_path):
    snap = snapshot(None)
    snap.departures[0].ref = "rtt:x"
    app = Service(Store(tmp_path), lambda s, n: snap, lambda: NOW, lambda s, d: 1 / 0)
    assert app.scene(app.store.get()).stops == []


# --- the timetable ---

def test_the_timetable_is_never_called_live():
    snap = snapshot()
    snap.backup, snap.error = ["KGX", "STP"], "x"
    s = scene(snap)
    assert s.note == "TIMETABLE ONLY, not live - TfL Open Data" and s.updated.startswith("Made at")
    snap.backup, snap.source = ["KGX"], "rtt"
    assert scene(snap).note == "Some times are not live - Realtime Trains, TfL Open Data"


def test_live_times_are_not_replaced_by_the_timetable(tmp_path, monkeypatch):
    from trainframe import service
    monkeypatch.setattr(service, "RETRY_SECONDS", 0)
    good, planned = snapshot(), snapshot()
    good.error = planned.error = "x"
    planned.backup = ["KGX"]
    answers = [good, planned]
    app = Service(Store(tmp_path), lambda s, n: answers.pop(0), lambda: NOW)
    app.snapshot(app.store.get())
    assert not app.snapshot(app.store.get()).backup and not answers


# --- the first settings ---

def test_a_new_setup_has_two_boxes(tmp_path):
    s = Store(tmp_path).get()
    assert s.layout == "boxes2" and s.boxes[:2] == ["stations", "special"]


@pytest.mark.parametrize("saved", [{"stations": ["KGX"]}, {"layout": "classic"}, {"layout": "boxes4", "boxes": ["special", "station", "station", "station"]}])
def test_saved_settings_do_not_change(tmp_path, saved):
    (tmp_path / "settings.json").write_text(json.dumps(saved))
    s = Store(tmp_path).get()
    assert s.layout == saved.get("layout", "classic") and s.boxes == ["special", "station", "station", "station"]


@pytest.mark.parametrize("size", [(1200, 720), (750, 1250), (720, 1280)])
def test_a_small_panel_shows_the_times_of_the_first_settings(size):
    words = [t for *_, t in boxes(orange_side.svg(scene(), *size))]
    assert "15:05" in words and "Bedford" in words
