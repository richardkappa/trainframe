"""The list of frames: their settings, addresses, tokens, and the change from trainframe.settings import FrameStore, Store
from version 0.31."""
import io
import json
import re
import stat
from datetime import timedelta
from pathlib import Path

import pytest
from PIL import Image
from stub import NOW, make_snapshot
from test_app_panels import headers
from test_app_server import FRAME, SECRET, app, real_app  # noqa: F401  (fixtures)

from trainframe import server
from trainframe.frame_types import MODELS, NOT_YET, choices
from trainframe.frames import MAX_FRAMES, Frames
from trainframe.panels import DEFAULT, PANELS
from trainframe.service import Service
from trainframe.settings import SHARED, AppSettings, SettingsError, Store


def service(folder, clock=lambda: NOW):
    return Service(Store(folder), lambda s, n: make_snapshot(), clock)


def add(app, kind="eink", **more):
    status, _, body = app.post("/api/frames", {"add": True, "kind": kind, "model": "", "tall": True, **more})
    assert status == 200, body
    return json.loads(body)["id"]


def frames(app):
    return {f["id"]: f for f in json.loads(app.ask(app.settings, "GET", "/api/frames")[2])["frames"]}


def token(app, key):
    return json.loads(app.ask(app.settings, "GET", f"/api/access?id={key}")[2])["token"]


def boards():
    """A part of boards/boards.json of aitjcize/esp32-photoframe (MIT License), 2026-12-31."""
    return json.loads((Path(__file__).parent / "boards.json").read_text())


def test_the_models_agree_with_the_firmware():
    known = {b["id"]: b for b in boards()}
    assert {b for m in MODELS.values() for b in m.boards} == set(known) - NOT_YET
    colours = {"6-color": "spectra6", "16-level": "gc16", "4-level": "gc4", "black": "bw", "6": "spectra6"}
    for m in MODELS.values():
        w, h, kind = m.panel
        assert m.on(True).tall and not m.on(False).tall and m.on(m.tall) in PANELS.values() and not m.on(m.tall).turned
        for b in m.boards:
            assert known[b]["resolution"] == [w, h] and m.inches in known[b]["display"]
            if panels := known[b].get("panels"):        # one of the panels that this board can have
                assert any(p["label"].startswith(m.inches) and
                           {"spectra6": "Spectra 6", "gc4": "4-level gray", "bw": "black and white"}.get(kind, "") in p["label"]
                           for p in panels)
            else:
                assert next(v for k, v in colours.items() if k in known[b]["display"]) == kind
    # Each panel that a board can have is in the list.
    for b in known.values():
        for p in b.get("panels", []):
            assert any(b["id"] in m.boards and p["label"].startswith(m.inches) for m in MODELS.values()), p
    assert sum(len(g) for g in choices()["models"].values()) == len(MODELS)


def test_the_page_has_correct_tags_and_no_old_print_button():
    page = server.PAGE.decode()
    for tag in ("section", "aside", "details", "form", "div"):
        assert len(re.findall(rf"<{tag}[ >]", page)) == page.count(f"</{tag}>"), tag
    assert "Show as an A4 print" not in page
    ids = re.findall(r'\bid="([\w-]+)"', page)
    assert len(ids) == len(set(ids))
    made = {"ldbws_key", "rtt_token", "photo_token"}        # the script makes these
    assert set(re.findall(r'\$\("([\w-]+)"\)', page)) <= set(ids) | made


def test_two_frames_have_their_own_settings(app):
    app.store.update({"rtt_token": SECRET, "photo_url": "http://photos/1", "photo_token": SECRET, "push_schedule": True, "background": "blue"})
    key = add(app, name="  Bedroom\n frame ", model="photopainter", tall=False)
    f = frames(app)[key]
    assert f["name"] == "Bedroom frame" and f["panel"] == "7.3-inch, six colours, landscape" and f["path"] == f"/frame/{key}.png"
    own = app.service.store_of(key)
    assert own.get().background == "blue" and not own.get().push_schedule and own.get().photo_url == own.get().photo_token == ""
    assert own.get().rtt_token == SECRET and SECRET not in own.path.read_text()      # a shared key is in one file only
    assert stat.S_IMODE(own.path.stat().st_mode) == 0o600
    status, _, body = app.post("/api/settings", {"frame": key, "stations": ["EUS"], "interval_minutes": 60, "background": "green"})
    assert status == 200 and json.loads(body)["settings"]["stations"] == ["EUS"] and json.loads(body)["rules"] == ["0 6-21 *"]
    assert app.store.get().stations == ["KGX", "STP"] and app.store.get().background == "blue"
    assert app.post("/api/settings", {"frame": key, "demo": False})[0] == 400
    assert app.post("/api/settings", {"frame": key, "clear_keys": ["rtt_token"]})[0] == 400
    app.post("/api/settings", {"prepare_minutes": 5})
    assert own.get().prepare_minutes == 5
    assert app.post("/api/settings", {"frame": "notthere", "background": "blue"})[0] == 400
    again = Service(Store(app.store.path.parent), lambda *a: make_snapshot(), lambda: NOW)      # after a restart
    assert again.store_of(key).get() == own.get() and again.frames.list() == app.service.frames.list()
    assert again.access_of(key).token == app.service.access_of(key).token


def test_each_frame_gets_its_own_picture_from_its_own_address(app):
    key = add(app, model="photopainter", tall=False)
    app.post("/api/settings", {"frame": key, "background": "blue"})
    main = app.ask(app.pictures, "GET", "/frame.png")
    own = app.ask(app.pictures, "GET", f"/frame/{key}.png")
    assert Image.open(io.BytesIO(own[2])).size == (800, 480) and Image.open(io.BytesIO(main[2])).size == (1200, 1600)
    # The report goes before the selection, and the page says that they are different.
    p = PANELS["1200x1600-spectra6-portrait"]
    _, _, body = app.ask(app.pictures, "GET", f"/frame/{key}.png", headers=headers(p))
    assert Image.open(io.BytesIO(body)).size == (1200, 1600)
    app.service.keep_picture("192.168.0.9", headers(p), "tag", body, False, p, key)
    f = frames(app)[key]
    assert "7.3-inch" in f["differs"] and "13.3 or 7.09-inch" in f["differs"]
    f = {x["id"]: x for x in json.loads(app.post("/api/frames", {"id": key, "use_report": True})[2])["frames"]}[key]
    assert f["differs"] is None and f["model"] == "" and f["tall"] is True
    f = {x["id"]: x for x in json.loads(app.post("/api/frames", {"id": key, "model": "ee02-7", "tall": True})[2])["frames"]}[key]
    assert f["panel"] == "7.09-inch, six colours, portrait"
    assert app.ask(app.pictures, "GET", f"/frame/{key}.epdgz")[2][:2] == b"\x1f\x8b"
    assert app.ask(app.pictures, "GET", "/frame/abcdefgh.png")[0] == 404
    # A new address on the home network changes nothing.
    app.service.keep_picture("192.168.0.77", headers(p), "tag", body, False, p, key)
    assert len(frames(app)) == 2


def test_the_token_of_a_frame_opens_only_its_own_address(app):
    a, b = add(app), add(app, "screen", model="1920x1080", tall=False)
    app.store.update({"require_token": True})
    tokens = {"": app.service.access.token, a: token(app, a), b: token(app, b)}
    assert len(set(tokens.values())) == 3
    paths = {"": "/frame.png", a: f"/frame/{a}.png", b: f"/frame/{b}.png"}
    for who, path in paths.items():
        for other, t in tokens.items():
            status = app.ask(app.pictures, "HEAD", path, headers={"Authorization": f"Bearer {t}"})[0]
            assert status == (200 if who == other else 401), (who, other)
    assert app.ask(app.pictures, "HEAD", "/screen/1920x1080.png", headers={"Authorization": f"Bearer {tokens['']}"})[0] == 200
    assert app.ask(app.pictures, "HEAD", "/screen/1920x1080.png", headers={"Authorization": f"Bearer {tokens[a]}"})[0] == 401
    assert app.ask(app.pictures, "GET", "/frame/abcdefgh.png")[0] == 401


def test_a_computer_screen(app):
    key = add(app, "screen", model="2560x1440", tall=True, name="Study")
    _, h, body = app.ask(app.pictures, "GET", f"/frame/{key}.png")
    assert Image.open(io.BytesIO(body)).size == (1440, 2560) and h["X-Image-Id"] is None
    assert app.ask(app.pictures, "GET", f"/frame/{key}.png", headers={"If-None-Match": h["ETag"]})[0] == 304
    assert app.ask(app.pictures, "GET", f"/frame/{key}.epdgz")[0] == 404
    assert frames(app)[key]["seen"] == "2027-02-03 15:00"
    assert app.ask(app.settings, "GET", f"/api/frame-picture?id={key}")[2][:4] == b"\x89PNG"


@pytest.mark.parametrize("tall", [True, False])
def test_the_a4_print_is_only_in_home_assistant(app, tall):
    key = add(app, "a4", tall=tall)
    size = (2480, 3508) if tall else (3508, 2480)
    assert frames(app)[key]["path"] is None
    for ext in ("png", "epdgz", "pdf"):
        assert app.ask(app.pictures, "GET", f"/frame/{key}.{ext}")[0] == 404
    status, h, body = app.ask(app.settings, "GET", f"/api/print.png?id={key}&save=1")
    assert status == 200 and Image.open(io.BytesIO(body)).size == size and h["Content-Disposition"].startswith("attachment")
    status, h, body = app.ask(app.settings, "GET", f"/api/print.pdf?id={key}")
    assert status == 200 and body.startswith(b"%PDF") and h["Content-Type"] == "application/pdf"
    assert h["Content-Disposition"].startswith("inline")
    box = [float(x) for x in re.search(rb"/MediaBox \[([\d. ]+)\]", body)[1].split()]
    assert sorted(round(x * 25.4 / 72) for x in box[2:]) == [210, 297]
    assert app.ask(app.settings, "GET", "/api/print.pdf")[0] == 404         # the main frame is not a print
    assert Image.open(io.BytesIO(app.post("/api/preview", {"frame": key})[2])).size == (size[0] // 3, size[1] // 3)
    app.settings.ingress_only = True
    assert app.ask(app.settings, "GET", f"/api/print.pdf?id={key}")[0] == 403


def test_a_print_at_night_has_trains(app):
    key = add(app, "a4")
    by_day = app.service.print_a4(key, False)
    app.service.clock = lambda: NOW.replace(hour=23, minute=10)
    from trainframe import render
    seen = []
    keep, render.render_a4 = render.render_a4, lambda scene, *a, **k: seen.append(scene) or b""
    try:
        app.service.print_a4(key, False)
    finally:
        render.render_a4 = keep
    assert by_day and hasattr(seen[0], "groups")         # not a night picture


@pytest.mark.parametrize("bad", [{"kind": "x"}, {"kind": "eink", "model": "picpak"}, {"kind": "screen", "model": "9x9"}, {"kind": "a4", "tall": "yes"},
                                 {"kind": "eink", "model": ["x"]}, {"kind": "a4", "copy_from": "notthere"}])
def test_a_bad_type_is_refused(app, bad):
    assert app.post("/api/frames", {"add": True, "tall": True, **bad})[0] == 400
    assert len(frames(app)) == 1


def test_the_list_has_a_maximum(tmp_path):
    f = Frames(tmp_path)
    for _ in range(MAX_FRAMES - 1):
        f.add({"kind": "a4", "tall": True})
    with pytest.raises(SettingsError):
        f.add({"kind": "a4", "tall": True})


def test_remove(app):
    folder = app.store.path.parent
    key = add(app)
    app.ask(app.pictures, "GET", f"/frame/{key}.png")
    assert any(k.startswith(key) for k in app.service._facts)
    app.post("/api/frames", {"id": key, "remove": True})
    assert app.ask(app.pictures, "GET", f"/frame/{key}.png")[0] == 404
    assert not [p.name for p in folder.iterdir() if key in p.name] and not any(key in k for k in app.service._facts)
    assert not any(k[-1] == key for k in app.service._asked)
    assert app.post("/api/frames", {"id": key, "remove": True})[0] == 400


def test_a_deleted_main_frame_hides_and_comes_back(app):
    main = app.service.frames.main
    entry = lambda: next(f for f in app.service.frames.list() if f["id"] == main)
    app.post("/api/frames", {"id": main, "remove": True})
    assert not entry()["hidden"]                    # the only frame always shows
    key = add(app)
    app.post("/api/frames", {"id": main, "remove": True})
    assert entry()["hidden"]
    assert app.ask(app.pictures, "GET", "/frame.png")[0] == 200
    assert entry()["hidden"]                        # a browser is not a frame
    headers = {"X-Display-Width": "1200", "X-Display-Height": "1600", "X-Battery-Percentage": "80"}
    assert app.ask(app.pictures, "GET", "/frame.png", headers=headers)[0] == 200
    assert not entry()["hidden"]
    app.post("/api/frames", {"id": main, "remove": True})
    app.post("/api/frames", {"id": key, "remove": True})
    assert not entry()["hidden"]


def test_the_times_go_one_time_to_each_frame(app):
    app.store.update({"push_schedule": True})
    key = add(app)
    app.service.store_of(key).update({"push_schedule": True, "interval_minutes": 60})
    push = lambda who, stamp, address="": app.service.schedule_push(
        {"X-Config-Last-Updated": stamp, "X-Config-Format": "2", "X-Rotation-Schedule": "00000000"}, who, address)
    # Two frames with the old address, and one with its own; all have the same schedule id.
    three = [("", "10.0.0.1"), ("", "10.0.0.2"), (key, "10.0.0.3")]
    first = [push(who, "100", a) for who, a in three]
    assert all(first) and "*/15" in first[0] and first[0] == first[1] and "*/15" not in first[2]
    assert [push(who, "100", a) for who, a in three] == first       # they did not take them
    for stamp in ("200", "300", "300"):                             # they took them; then a person changed the frames
        assert [push(who, stamp, a) for who, a in three] == [None] * 3
    assert push(key, "300", "10.0.0.99") is None                    # a new home address
    app.store.update({"interval_minutes": 30})
    assert [bool(push(who, "300", a)) for who, a in three] == [True, True, False]


def test_different_times_are_prepared_for_each_frame(tmp_path):
    clock = [NOW]
    s = service(tmp_path, lambda: clock[0])
    key = s.add_frame({"kind": "eink", "model": "photopainter", "tall": False})
    s.store_of(key).update({"interval_minutes": 30})
    s.frame()
    s.frame(panel=PANELS["800x480-spectra6-landscape"], who=key)
    clock[0] = NOW + timedelta(minutes=13)
    assert s.prepare() and set(s._ready) == {""}
    clock[0] = NOW + timedelta(minutes=28)
    assert s.prepare() and set(s._ready) == {"", key} and not s.prepare()


def test_two_frames_with_the_same_trains_use_the_same_data(app):
    key = add(app)
    app.post("/api/settings", {"frame": key, "background": "blue", "layout": "boxes3"})
    app.ask(app.pictures, "HEAD", "/frame.png")
    calls = app.calls
    app.ask(app.pictures, "HEAD", f"/frame/{key}.png")
    assert app.calls <= calls + 1           # one more only if a box needs the special trains
    app.post("/api/settings", {"frame": key, "layout": "classic"})
    calls = app.calls
    app.ask(app.pictures, "HEAD", f"/frame/{key}.png")
    assert app.calls == calls


OLD = {"aaaaaaaaaaaa": {"number": 1, "address": "10.0.0.1", "seen": "2027-02-01 10:00", "name": "Hall", "tag": "x", "battery": 50},
       "bbbbbbbbbbbb": {"number": 2, "address": "10.0.0.2", "seen": "2027-02-03 10:00", "panel": "800x480-gc4-landscape"}}


def old_data(folder):
    """The data folder of version 0.31, with two frames."""
    saved = {"stations": ["EUS"], "ldbws_key": SECRET, "layout": "boxes3", "photo_token": "PHOTO", "photo_url": "http://p/1",
             "interval_minutes": 60, "background": "blue"}
    (folder / "settings.json").write_text(json.dumps(saved))
    (folder / "access-token.txt").write_text("T" * 43)
    (folder / "frames.json").write_text(json.dumps(OLD))
    (folder / "frame-aaaaaaaaaaaa.png").write_bytes(b"picture")
    (folder / "pushed.json").write_text(json.dumps({"payload": "p", "stamp": "1"}))


def test_the_setup_of_version_0_31_continues(tmp_path):
    old_data(tmp_path)
    before = (tmp_path / "settings.json").read_text()
    s = service(tmp_path)
    assert (tmp_path / "settings.json").read_text() == before               # not changed: an older version can still use it
    assert s.access.token == "T" * 43
    main, hall = s.frames.list()                    # the last frame that asked is the main one
    assert (main["id"], main["name"], main["main"], main["path"]) == ("bbbbbbbbbbbb", "Frame 2", True, "/frame.png")
    assert (hall["id"], hall["name"], hall["battery"], hall["old"]) == ("aaaaaaaaaaaa", "Hall", 50, True)
    assert s.frames.picture("aaaaaaaaaaaa") == b"picture"
    assert s.store_of("aaaaaaaaaaaa").get() == s.store.get() and s.store.get().stations == ["EUS"]
    assert SECRET not in (tmp_path / "settings-aaaaaaaaaaaa.json").read_text()
    assert s.frames.by_address("10.0.0.1") == "aaaaaaaaaaaa" and s.frames.by_address("10.0.0.9") == ""
    assert s._pushed == {"@10.0.0.2": {"payload": "p", "stamp": "1"}}
    s.store_of("aaaaaaaaaaaa").update({"background": "green"})
    again = service(tmp_path)                       # a second start changes nothing
    assert again.frames.list() == s.frames.list() and again.store_of("aaaaaaaaaaaa").get().background == "green"
    assert again.store.get().background == "blue"


def test_a_stop_in_the_migration_loses_nothing(tmp_path, monkeypatch):
    old_data(tmp_path)
    monkeypatch.setattr(Frames, "save", lambda self: None)      # the app stopped before the last step
    service(tmp_path).store_of("aaaaaaaaaaaa")
    monkeypatch.undo()
    assert json.loads((tmp_path / "frames.json").read_text()) == OLD
    assert [f["name"] for f in service(tmp_path).frames.list()] == ["Frame 2", "Hall"]


def test_the_old_addresses_give_the_same_pictures(tmp_path):
    (tmp_path / "a").mkdir()
    old_data(tmp_path / "a")
    s = service(tmp_path / "a")
    from trainframe import render
    now = s.store.get()
    assert s.frame()[0] == render.etag(s.scene(now), now.style, "frame-png")
    assert s.screen(1920, 1080)[0] == render.etag(s.scene(now), now.style, "1920x1080")
    assert s.frame(who="aaaaaaaaaaaa")[0] == s.frame()[0]


def test_a_damaged_list_keeps_the_settings(tmp_path):
    s = service(tmp_path)
    key = s.add_frame({"kind": "eink", "tall": True, "name": "Hall"})
    s.store_of(key).update({"stations": ["EUS"]})
    (tmp_path / "frames.json").write_text("{broken")
    again = service(tmp_path)
    assert (tmp_path / "frames.bad").exists() and again.frames.ids() == [key]
    assert again.store_of(key).get().stations == ["EUS"]


def test_two_frames_on_the_old_address_give_a_notice(tmp_path):
    f = Frames(tmp_path)
    ask = lambda address: f.saw("", address, {}, "t", lambda: buf.getvalue(), DEFAULT, True)
    buf = io.BytesIO()
    Image.new("RGB", (4, 4)).save(buf, "PNG")
    for a in ("10.0.0.1", "10.0.0.1", "10.0.0.2", "10.0.0.2"):
        ask(a)
    assert not f.list()[0]["several"]               # the router gave a new address
    ask("10.0.0.1")
    assert f.list()[0]["several"]
    f.add({"kind": "eink", "tall": True})
    assert not f.list()[0]["several"]


def test_the_home_address(app):
    for given, saved in (("http://192.168.0.5/", "192.168.0.5:8765"), ("ha.local:9000", "ha.local:9000"), ("", "")):
        app.store.update({"home_address": given})
        assert app.store.get().home_address == saved
    for bad in ("a b", "x/y", "https://x", '"><b>'):
        with pytest.raises(SettingsError):
            app.store.update({"home_address": bad})
    app.ask(app.pictures, "GET", "/frame.png", headers={**FRAME, "Host": "192.168.0.5:8765"})
    assert app.service.frame_status["host"] == "192.168.0.5:8765"
    for other in ("example.com", "8.8.8.8:80", "localhost:1"):
        app.ask(app.pictures, "GET", "/frame.png", headers={**FRAME, "Host": other})
        assert app.service.frame_status["host"] == ""


def test_the_shared_settings_are_real():
    assert set(SHARED) <= set(vars(AppSettings()))


def test_each_frame_has_its_own_stations_for_special_trains(tmp_path):
    from trainframe.settings import FrameStore, Store
    main = Store(tmp_path)
    main.update({"special_stations": ["VIC"]})
    (tmp_path / "settings-abcdefgh.json").write_text('{"stations": ["KGX"]}')     # a frame of version 1.0.0
    frame = FrameStore(main, "abcdefgh")
    assert frame.get().special_stations == ["VIC"]
    frame.update({"special_stations": ["PAD"]})
    main.update({"special_stations": []})
    assert FrameStore(main, "abcdefgh").get().special_stations == ["PAD"] and main.get().special_stations == []
