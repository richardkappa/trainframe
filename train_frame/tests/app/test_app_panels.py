"""All the panels of the esp32-photoframe firmware."""
import gzip
import io
import json
import re
import threading
from datetime import timedelta

import numpy as np
import pytest
from PIL import Image
from stub import NOW, make_snapshot
from test_app_server import FRAME, app, real_app  # noqa: F401  (a fixture)

from trainframe import render, schedule
from trainframe.model import SpecialTrain
from trainframe.panels import DEFAULT, PANELS, asked, reported
from trainframe.render import palette
from trainframe.render.styles import orange_side
from trainframe.service import MAX_ASKED, Service
from trainframe.settings import AppSettings, Store

SMALL = [p for p in PANELS.values() if p.width < 1000]


def scene(snap=None, **settings):
    art = settings.pop("force_art", None)
    return render.build_scene(snap or make_snapshot(), AppSettings(**settings), NOW, 80, art)


def headers(p, **more):
    return {"X-Firmware-Version": "v2.28.0", "X-Display-Width": str(p.width), "X-Display-Height": str(p.height),
            "X-Display-Type": p.kind, "X-Display-Orientation": "portrait" if p.tall else "landscape", **more}


def firmware_takes(png, p):
    """pixel_in_output_palette() and check_processed_png() in main/image_processor.c."""
    im = Image.open(io.BytesIO(png))
    assert im.size == (p.width, p.height) and not im.info.get("interlace")
    assert im.mode == "P"                       # the firmware refuses the PNG type "gray"
    rgb = {c for _, c in im.convert("RGB").getcolors()}
    if p.kind == "spectra6":
        return rgb <= {(0, 0, 0), (255, 255, 255), (255, 255, 0), (255, 0, 0), (0, 0, 255), (0, 255, 0)}
    step = {"gc16": 1, "gc4": 5, "bw": 15}[p.kind]
    return all(r == g == b and r % (17 * step) == 0 for r, g, b in rgb)


def test_the_list_agrees_with_boards_json():
    # boards/boards.json of the firmware: 6 types, and each can hang in 2 directions
    assert len(PANELS) == 12 and all(PANELS[p.name] is p for p in PANELS.values())
    assert {(p.width, p.height, p.kind) for p in PANELS.values()} == {
        (1200, 1600, "spectra6"), (800, 480, "spectra6"), (800, 480, "gc4"), (800, 480, "bw"), (1872, 1404, "gc16"), (960, 540, "gc16")}


@pytest.mark.parametrize("p", PANELS.values(), ids=PANELS)
def test_the_frame_shows_each_picture_as_it_is(p):
    night = render.build_night(NOW, 15)
    for sc in (scene(layout="boxes4"), night):
        idx = render.panel_pixels(sc, "x", p)
        png = render.encode(idx, "png", p)
        assert firmware_takes(png, p)
        raw = np.frombuffer(gzip.decompress(render.encode(idx, "epdgz", p)), np.uint8).reshape(p.height, p.width // 2)
        codes = np.stack([raw >> 4, raw & 15], 2).reshape(p.height, p.width)
        rgb = np.asarray(Image.open(io.BytesIO(png)).convert("RGB"))
        assert (codes * 17 == rgb[..., 0]).all() if p.levels else set(np.unique(codes)) <= set(palette.EPD_CODES)
        # A person sees the picture upright: geometry_fill_row() of the firmware takes native (x, y) from (y, height - 1 - x).
        looks = Image.open(io.BytesIO(render.encode(idx, "looks", p)))
        assert looks.size == p.view
        upright, native = np.asarray(looks), np.asarray(Image.open(io.BytesIO(png)))
        for x, y in ((0, 0), (17, 401), (p.width - 1, 5), (333, p.height - 1)):
            assert native[y, x] == (upright[upright.shape[0] - 1 - x, y] if p.turned else upright[y, x])


@pytest.mark.parametrize("p", PANELS.values(), ids=PANELS)
def test_the_report_of_a_frame_selects_the_panel(p):
    assert reported(headers(p)) == p
    assert asked(headers(p), "panel=800x480-bw-portrait") == p      # the report comes first
    assert asked({}, f"panel={p.name}") == p


def test_reports_that_are_not_complete_or_not_known():
    def size(w, h, **more):
        return {"X-Display-Width": w, "X-Display-Height": h, **more}
    assert reported({}) is None and asked({}) is None and asked({}, "panel=9999x9999-bw-portrait") is None
    assert reported(size("1200", "1600")) == DEFAULT
    assert reported(size("1872", "1404")).name == "1872x1404-gc16-landscape"
    assert reported(size("800", "480")).kind == "spectra6"
    assert reported(size("800", "480", **{"X-Color-Palette": '{"black_y":0.009,"white_y":0.65}'})).kind == "bw"
    for w, h in (("99999", "99999"), ("480", "800"), ("0800", "480"), ("-1", "480"), ("800", None), ("8e2", "480")):
        assert reported(size(w, h)) is None and asked(size(w, h), "panel=800x480-bw-portrait") is None
    assert reported(size("800", "480", **{"X-Display-Type": "acep"})) is None


def test_the_server_gives_each_frame_its_own_picture(app):
    tags = set()
    for name in ("800x480-gc4-portrait", "960x540-gc16-landscape", "1200x1600-spectra6-portrait"):
        p = PANELS[name]
        status, h, body = app.ask(app.pictures, "GET", "/frame.png", headers=headers(p))
        assert status == 200 and firmware_takes(body, p)
        assert app.ask(app.pictures, "GET", "/frame.png", headers=headers(p, **{"If-None-Match": h["ETag"]}))[0] == 304
        tags.add(h["ETag"])
    assert len(tags) == 3 and app.calls == 1            # the same trains
    _, h, body = app.ask(app.pictures, "GET", "/frame.png?panel=800x480-bw-landscape")
    assert firmware_takes(body, PANELS["800x480-bw-landscape"])
    _, h, body = app.ask(app.pictures, "GET", "/frame.png", headers=headers(DEFAULT, **{"X-Display-Width": "20000"}))
    assert Image.open(io.BytesIO(body)).size == (1200, 1600)


def test_the_usual_frame_keeps_its_etag(tmp_path):
    s = Service(Store(tmp_path), lambda *a: make_snapshot(), lambda: NOW)
    assert s.frame()[0] == s.frame(panel=DEFAULT)[0] == render.etag(s.scene(s.store.get()), "orange_side", "frame-png")


def test_the_page_shows_the_picture_upright(app):
    kept, keep = threading.Event(), app.service.keep_picture

    def keep_and_tell(*args, **kw):
        keep(*args, **kw)
        kept.set()
    app.service.keep_picture = keep_and_tell
    app.ask(app.pictures, "GET", "/frame.png", headers=headers(PANELS["800x480-gc4-portrait"]))
    assert kept.wait(20)
    f, = json.loads(app.ask(app.settings, "GET", "/api/frames")[2])["frames"]
    assert f["panel"] == "7.5 or 3.97-inch, 4 grays, portrait" and f["shape"] == [480, 800] and f["advice"] == []
    small = Image.open(io.BytesIO(app.ask(app.settings, "GET", f"/api/frame-picture?id={f['id']}")[2]))
    assert small.size == (384, 640)
    assert np.asarray(small.convert("L"))[-6:].std() < 40 < np.asarray(small.convert("L"))[60:180].std()     # the train is at the top
    assert Service(app.store, lambda *a: None, lambda: NOW).panel.name == "800x480-gc4-portrait"             # after a restart
    body = app.post("/api/preview", {"kind": "frame"})[2]
    assert Image.open(io.BytesIO(body)).size == (480, 800)
    body = app.post("/api/preview", {"kind": "960x540-gc16-landscape"})[2]
    assert Image.open(io.BytesIO(body)).size == (960, 540)
    assert "1872x1404-gc16-portrait" in json.loads(app.ask(app.settings, "GET", "/api/settings")[2])["choices"]["panels"]


def test_the_pictures_for_all_the_frames_are_ready_early(tmp_path):
    clock = [NOW]
    s = Service(Store(tmp_path), lambda *a: make_snapshot(), lambda: clock[0])
    two = [PANELS["800x480-bw-landscape"], PANELS["960x540-gc16-landscape"]]
    for p in two:
        s.frame(panel=p)
    assert {k[2] for k in s._asked} == set(two)         # not the usual panel: no frame has it
    clock[0] = NOW + timedelta(minutes=13)
    assert schedule.to_prepare(s.store.get(), clock[0]) and s.prepare()
    made = len(s._pictures)
    assert made == 2
    clock[0] = NOW + timedelta(minutes=15)
    for p in two:
        s.frame(panel=p)[1]()
    assert len(s._pictures) == made
    for p in PANELS.values():
        s.frame(panel=p)
    assert len(s._asked) == MAX_ASKED
    clock[0] += timedelta(days=2)
    s.frame(panel=two[0])
    assert {k[2] for k in s._asked} == {two[0]}


@pytest.mark.parametrize("p", SMALL, ids=lambda p: p.name)
@pytest.mark.parametrize("train", ["377", "801", "steam", "BUS", "CR4000"])
def test_the_train_is_large_and_clear_on_a_small_panel(p, train):
    w, h = render.AREAS[p.view]
    svg = orange_side.svg(scene(force_art=train), w, h, p.levels)
    x, y, s = map(float, re.search(r'<g transform="translate\((-?[\d.]+),(-?[\d.]+)\) scale\(([\d.]+)\)">', svg).groups())
    own = render.art.drawings()[train]
    t = render.art.whole(own.folder)
    assert (396 - t.top) * s >= h * (.17 if p.tall else .25)            # the height of the train
    if not p.tall:
        assert x + t.front[1] * s <= w                                  # the first vehicle is complete
    if p.levels:                                                        # a white edge around it
        assert 'filter="url(#halo' in svg


def test_a_special_train_near_home_is_on_a_small_panel():
    near = make_snapshot(special=SpecialTrain("Steam at home", NOW + timedelta(hours=2), "X", "steam", True, "s"))
    far = make_snapshot(special=SpecialTrain("Steam at home", NOW + timedelta(days=9), "X", "steam", None, "s"))
    for area, both in (((1200, 720), False), ((750, 1250), True)):
        assert "Steam at home" in orange_side.svg(scene(near), *area)
        assert ("Steam at home" in orange_side.svg(scene(far), *area)) == both
        assert "Bedford" in orange_side.svg(scene(far), *area)


def test_a_late_time_is_clear_without_red():
    snap = make_snapshot([("KGX", "A", "LO", "378", [5, 20])])
    snap.departures[1].expected += timedelta(minutes=4)
    svg = orange_side.svg(scene(snap), 1200, 1600, 16)
    assert ">late<" in svg and f'fill="{orange_side.C["RED"]}" text-anchor="start">late<' not in svg
    snap.departures[1].expected = snap.departures[1].scheduled
    assert ">late<" not in orange_side.svg(scene(snap), 1200, 1600, 16)