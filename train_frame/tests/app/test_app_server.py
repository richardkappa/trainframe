import hashlib
import http.client
import io
import json
import socket
import stat
import threading
import time
from datetime import datetime, timedelta

import numpy as np
import pytest
from PIL import Image
from stub import NOW, STOP, make_snapshot

from trainframe import files, render, server
from trainframe.access import Access
from trainframe.data import tfl
from trainframe.data.http import DataError
from trainframe.model import Station
from trainframe.panels import DEFAULT, PANELS
from trainframe.render import palette, raster
from trainframe.schedule import config_payload, cron_rules, off_schedule
from trainframe.service import Service
from trainframe.settings import AppSettings, SettingsError, Store, merge, public

SECRET = "sk-very-secret-value"


class App:
    def __init__(self, tmp_path):
        self.snap = make_snapshot()
        self.calls = 0

        def provider(settings, now):
            self.calls += 1
            return self.snap

        self.store = Store(tmp_path)
        self.service = Service(self.store, provider, lambda: NOW)
        self.pictures = server.Server(("127.0.0.1", 0), server.PictureHandler, self.service, "pictures")
        self.settings = server.Server(("127.0.0.1", 0), server.SettingsHandler, self.service, "settings", False)
        for s in (self.pictures, self.settings):
            threading.Thread(target=s.serve_forever, args=(STOP,), daemon=True).start()

    def ask(self, which, method, path, body=None, headers=None):
        c = http.client.HTTPConnection("127.0.0.1", which.server_port, timeout=30)
        c.request(method, path, json.dumps(body) if body is not None else None, headers or {})
        r = c.getresponse()
        return r.status, r.headers, r.read()

    def post(self, path, body):
        return self.ask(self.settings, "POST", path, body, {"X-Train-Frame": "1", "Content-Type": "application/json"})


@pytest.fixture
def real_app(tmp_path):
    a = App(tmp_path)
    yield a
    a.pictures.shutdown()
    a.settings.shutdown()


@pytest.fixture
def app(real_app, monkeypatch):
    """The app with a quick six-colour step: most tests here are about HTTP, not about the pixels."""
    def quick(svg, width, height, inks):
        idx = np.zeros((height, width), np.uint8)       # different for each drawing
        idx[0, :256] = np.unpackbits(np.frombuffer(hashlib.sha256(svg.encode()).digest(), np.uint8))
        return idx
    monkeypatch.setattr(raster, "six_colour", quick)
    return real_app


def test_the_server_sends_a_real_picture(real_app):
    status, _, body = real_app.ask(real_app.pictures, "GET", "/frame.png")
    im = Image.open(io.BytesIO(body)).convert("RGB")
    assert status == 200 and im.size == (1200, 1600)
    assert {c for _, c in im.getcolors()} <= set(palette.PANEL) and len(im.getcolors()) > 3
    looks = Image.open(io.BytesIO(real_app.post("/api/preview", {"kind": "frame"})[2])).convert("RGB")
    assert looks.size == (1200, 1600) and {c for _, c in looks.getcolors()} <= set(palette.LOOKS)


def at_the_same_time(*calls):
    """Start all the calls together. Returns the results."""
    out, start = [None] * len(calls), threading.Barrier(len(calls))

    def run(i):
        start.wait(10)
        try:
            out[i] = calls[i]()
        except RuntimeError as e:
            out[i] = e
    threads = [threading.Thread(target=run, args=(i,)) for i in range(len(calls))]
    for t in threads:
        t.start()
    for t in threads:
        t.join(20)
    return out


def test_the_same_picture_is_not_made_two_times_at_once(tmp_path, monkeypatch):
    service = Service(Store(tmp_path), lambda *a: make_snapshot(), lambda: NOW)
    made, now, most, lock = [], [], [], threading.Lock()

    def slow(scene, style, fmt, panel):
        with lock:
            made.append((fmt, panel.name))
            now.append(1)
            most.append(len(now))
        time.sleep(0.3)
        with lock:
            now.pop()
        if fmt == "epdgz":
            raise RuntimeError("no picture")
        return f"{fmt} {panel.name}".encode()
    monkeypatch.setattr(render, "render_frame", slow)
    make = service.frame()[1]
    assert at_the_same_time(*[make] * 4) == [f"png {DEFAULT.name}".encode()] * 4
    assert make() and len(made) == 1                        # kept

    def preview():
        return service.preview(service.store.get(), "frame", None)
    preview()                                               # the first one reads the drawings, and that is slow
    made.clear()
    assert len(set(at_the_same_time(preview, preview, preview))) == 1 and len(made) == 1
    assert len(service._pictures) == 1                      # a preview does not take the place of a picture
    others = [service.frame(panel=p)[1] for p in list(PANELS.values())[:5]]
    most.clear()
    assert len(set(at_the_same_time(*others))) == 5 and max(most) == 2      # the limit for the memory
    made.clear()
    bad = service.frame("epdgz")[1]
    assert all(isinstance(r, RuntimeError) for r in at_the_same_time(bad, bad)) and len(made) == 1
    with pytest.raises(RuntimeError):
        bad()                                               # an error is not kept: the next request tries again
    assert len(made) == 2 and not service._making


def test_frame_gets_200_then_304_then_a_new_picture(app):
    fw = {"X-Battery-Percentage": "80", "X-Firmware-Version": "v2.28.0", "X-Display-Width": "1200", "X-Display-Height": "1600"}
    status, h, body = app.ask(app.pictures, "GET", "/frame.png", headers=fw)
    assert status == 200 and body[:4] == b"\x89PNG" and h["Content-Type"] == "image/png"
    assert int(h["Content-Length"]) == len(body) and "X-Config-Payload" not in h
    fw.update({"If-None-Match": h["ETag"], "X-Battery-Percentage": "79"})
    status, h2, body = app.ask(app.pictures, "GET", "/frame.png", headers=fw)
    assert status == 304 and body == b"" and h2["ETag"] == h["ETag"]
    assert app.calls == 1 and app.service.frame_status["battery"] == 79
    app.snap.departures[0].cancelled = True
    status, h3, _ = app.ask(app.pictures, "GET", "/frame.png", headers={"If-None-Match": h["ETag"]})
    assert status == 200 and h3["ETag"] != h["ETag"]


def test_facts_change_each_slot_and_do_not_repeat(tmp_path):
    clock = [NOW]
    snap = make_snapshot([("KGX", "A", "LO", "378", range(0, 60 * 24 * 3, 10))])
    Store(tmp_path).update({"night_picture": False})
    service = Service(Store(tmp_path), lambda s, n: snap, lambda: clock[0])
    seen, tags = [], []
    for i in range(60):
        clock[0] = NOW + timedelta(minutes=15 * i)
        first = service.scene(service.store.get())
        clock[0] += timedelta(minutes=3)                    # a retry, a computer, a preview
        assert service.scene(service.store.get()).fact == first.fact
        service.preview(service.store.get(), "1920x1080", None) if i == 0 else None
        assert Service(Store(tmp_path), lambda s, n: snap, lambda: clock[0]).scene(service.store.get()).fact == first.fact   # restart
        seen.append(first.fact)
        tags.append(first.fingerprint())
    assert all(a != b for a, b in zip(seen, seen[1:])) and len(set(seen)) > 8
    assert all(a != b for a, b in zip(tags, tags[1:]))


def test_no_304_without_if_none_match(app):
    assert [app.ask(app.pictures, "GET", "/frame.png")[0] for _ in "ab"] == [200, 200]


def test_other_pictures_and_paths(app):
    assert app.ask(app.pictures, "GET", "/frame.epdgz")[2][:2] == b"\x1f\x8b"
    assert app.ask(app.pictures, "GET", "/screen/1080x1920.png")[0] == 200
    assert app.ask(app.pictures, "HEAD", "/screen/1920x1080.png")[2] == b""
    assert app.ask(app.pictures, "GET", "/health")[0] == 200
    for p in ("/", "/api/settings", "/screen/9999x9999.png", "/../settings.json"):
        assert app.ask(app.pictures, "GET", p)[0] == 404
    assert app.ask(app.pictures, "POST", "/api/settings", {})[0] == 501


def test_picture_is_made_when_the_data_fails(tmp_path, capsys):
    def broken(settings, now):
        raise RuntimeError(SECRET)
    tag, make = Service(Store(tmp_path), broken, lambda: NOW).frame()
    assert make()[:4] == b"\x89PNG" and SECRET not in capsys.readouterr().out


def test_keys_go_in_but_never_come_out(app, capsys):
    status, _, body = app.post("/api/settings", {"ldbws_key": SECRET, "window_minutes": 20})
    assert status == 200 and SECRET.encode() not in body
    assert json.loads(body)["settings"]["ldbws_key_set"] is True and "ldbws_key" not in json.loads(body)["settings"]
    assert SECRET.encode() not in app.ask(app.settings, "GET", "/api/settings")[2]
    app.post("/api/settings", {"ldbws_key": ""})
    assert app.store.get().ldbws_key == SECRET                       # an empty box keeps the key
    assert stat.S_IMODE(app.store.path.stat().st_mode) == 0o600
    assert Store(app.store.path.parent).get().ldbws_key == SECRET
    app.snap = make_snapshot(error=f"bad key {SECRET}")
    app.service._snaps.clear()
    status, _, body = app.post("/api/check", {})
    assert status == 200 and SECRET.encode() not in body and b"[key]" in body
    app.post("/api/settings", {"clear_keys": ["ldbws_key"]})
    assert app.store.get().ldbws_key == ""
    out = capsys.readouterr()
    assert SECRET not in out.out + out.err


def test_settings_only_through_ingress(app):
    app.settings.ingress_only = True            # the caller is 127.0.0.1, not the ingress proxy
    assert app.ask(app.settings, "GET", "/")[0] == 403
    fake = {"X-Forwarded-For": server.INGRESS_PROXY, "X-Ingress-Path": "/x"}
    assert app.ask(app.settings, "GET", "/api/settings", headers=fake)[0] == 403
    assert app.post("/api/settings", {"window_minutes": 5})[0] == 403
    assert app.store.get().window_minutes == AppSettings().window_minutes


def test_ingress_proxy_address_is_accepted(app, monkeypatch):
    app.settings.ingress_only = True
    monkeypatch.setattr(server, "INGRESS_PROXY", "127.0.0.1")
    assert app.ask(app.settings, "GET", "/")[0] == 200


def test_local_mode_refuses_other_host_names_and_other_sites(app):
    assert app.ask(app.settings, "GET", "/api/settings", headers={"Host": "evil.example"})[0] == 403
    assert app.ask(app.settings, "POST", "/api/settings", {"window_minutes": 5})[0] == 403      # no X-Train-Frame


def test_preview(app):
    status, h, body = app.post("/api/preview", {"kind": "1920x1080", "art": "steam", "settings": {"background": "blue"}})
    assert status == 200 and body[:4] == b"\x89PNG" and app.store.get().background == "train"
    assert app.post("/api/preview", {"kind": "9x9"})[0] == 400


def test_a_station_can_be_found_by_its_name(app, monkeypatch):
    monkeypatch.setattr(tfl, "stops", lambda: {"940GZZCRXXX": ["Example Street Tram Stop", 51.37, -0.1]})

    def find(q):
        return [s["crs"] for s in json.loads(app.post("/api/station-search", {"q": q})[2])["stations"]]
    assert find("king's cross")[0] == "KGX" and "STP" in find("St Pancras")
    assert find("k") == [] and find("zzzzzz") == [] and len(find("london")) == 6
    assert find("example street tram") == ["940GZZCRXXX"]

    def no_answer():
        raise DataError("Tram stops: no connection")
    monkeypatch.setattr(tfl, "stops", no_answer)
    assert find("king's cross")[0] == "KGX" and find("example street tram") == []


def test_more_than_six_stations_are_refused_by_the_server(app):
    status, _, body = app.post("/api/settings", {"stations": ["KGX", "STP", "EUS", "VIC", "WAT", "LST", "PAD"]})
    assert status == 400 and b"maximum of 6" in body and app.store.get().stations == ["KGX", "STP"]


@pytest.mark.parametrize("bad", [
    {"postcode": "N1 9AL"}, {"walk_minutes": 15}, {"window_minutes": True}, {"interval_minutes": 7},
    {"start_hour": 23, "end_hour": 6}, {"stations": ["../x"]}, {"stations": "KGX"},
    {"list_mode": "x"}, {"style": "../../x"}, {"background": "pink"}, {"demo": 1}, {"nope": 1},
    {"manual_specials": [{"title": "", "when": "2027-01-01T10:00"}]}, {"manual_specials": [{"title": "x", "when": "soon"}]},
    {"manual_specials": [{"title": "x", "when": "2027-01-01T10:00", "near": "yes"}]},
    {"clear_keys": ["stations"]}, {"window_minutes": float("inf")}])
def test_bad_settings_are_refused(bad):
    with pytest.raises(SettingsError):
        merge(AppSettings(), bad)


def test_settings_defaults_and_specials(tmp_path):
    d = AppSettings()
    assert d.stations == ["KGX", "STP"] and d.rtt_token == ""
    assert d.manual_specials == [] and d.builtin_specials and d.interval_minutes == 15
    s = merge(d, {"manual_specials": [
        {"title": "B", "when": "2027-03-01T10:15", "place": "Victoria", "kind": "steam", "near": None},
        {"title": "A", "when": "2027-01-01T10:15", "near": True}]})
    assert [x["title"] for x in s.manual_specials] == ["A", "B"]
    assert s.manual_specials[0]["near"] is True and "near" not in s.manual_specials[1]
    assert not any(k in public(s) for k in ("ldbws_key", "rtt_token"))
    (tmp_path / "settings.json").write_text("{broken")
    assert Store(tmp_path).get() == AppSettings()
    assert (tmp_path / "settings.bad").exists()


def firmware_times(rules):
    """The rules as main/cron.c of the firmware reads them: minute hour day-of-week."""
    def field(f, lo, hi):
        out = set()
        for part in f.split(","):
            rng, _, step = part.partition("/")
            a, b = (lo, hi) if rng == "*" else [int(x) for x in (rng.split("-") * 2)[:2]]
            assert lo <= a <= b <= hi
            out |= set(range(a, b + 1, int(step or 1)))
        return out
    t = set()
    for r in rules:
        m, h, d = r.split(" ")
        assert d == "*"
        t |= {(x, y) for x in field(h, 0, 23) for y in field(m, 0, 59)}
    return sorted(t)


def test_cron_rules():
    assert cron_rules(AppSettings()) == ["*/15 6-20 *", "0 21 *"]
    t = firmware_times(cron_rules(AppSettings()))
    assert t[0] == (6, 0) and t[-1] == (21, 0) and len(t) == 61
    assert firmware_times(cron_rules(AppSettings(interval_minutes=120, end_hour=23)))[-2:] == [(22, 0), (23, 0)]
    assert firmware_times(cron_rules(AppSettings(start_hour=6, end_hour=7))) == [(6, 0), (6, 15), (6, 30), (6, 45), (7, 0)]
    assert len(firmware_times(cron_rules(AppSettings(interval_minutes=60)))) == 16


def test_config_payload_formats():
    s = AppSettings()
    assert json.loads(config_payload(s, None, None)) == {"config": {"auto_rotate": True, "rotate_cron": ["*/15 6-20 *", "0 21 *"]}}
    new = json.loads(config_payload(s, "2", "00000000"))["config"]
    assert new["rotate_schedules"] == [{"id": "00000000", "cron": ["*/15 6-20 *", "0 21 *"]}] and "rotate_cron" not in new
    assert config_payload(s, "2", None) is None and config_payload(s, "3", "00000000") is None


def test_schedule_is_pushed_one_time(app):
    def push(stamp):
        h = {"X-Config-Last-Updated": stamp, "X-Config-Format": "2", "X-Rotation-Schedule": "00000000"}
        return app.ask(app.pictures, "GET", "/frame.png", headers=h)[1].get("X-Config-Payload")
    assert push("100") is None                  # off is the default
    app.store.update({"push_schedule": True})
    assert push("100")
    assert push("100")                          # the frame did not take it: send it again
    assert push("200") is None                  # taken
    assert push("300") is None                  # a person changed the frame: leave it
    app.store.update({"interval_minutes": 60})
    assert push("300")


def test_a_frame_shows_on_the_page_with_its_picture(app):
    fw = {"X-Battery-Percentage": "80", "X-Firmware-Version": "v2.28.0"}
    app.ask(app.pictures, "GET", "/frame.png")                     # a browser is not a frame
    _, h, _ = app.ask(app.pictures, "GET", "/frame.png", headers=fw)
    app.ask(app.pictures, "GET", "/frame.png", headers={**fw, "If-None-Match": h["ETag"]})
    for _ in range(100):
        status, _, body = app.ask(app.settings, "GET", "/api/frames")
        frames = json.loads(body)["frames"]
        if frames and frames[0]["shown"]:
            break
        threading.Event().wait(0.1)
    assert [f["name"] for f in frames] == ["Frame 1"] and frames[0]["battery"] == 80
    status, _, picture = app.ask(app.settings, "GET", f"/api/frame-picture?id={frames[0]['id']}")
    assert status == 200 and picture[:4] == b"\x89PNG"
    assert app.ask(app.settings, "GET", "/api/frame-picture?id=../settings")[0] == 404
    status, _, body = app.post("/api/frames", {"id": frames[0]["id"], "name": "Hall"})
    assert json.loads(body)["frames"][0]["name"] == "Hall"
    _, _, body = app.post("/api/frames", {"id": frames[0]["id"], "remove": True})
    assert json.loads(body)["frames"] == []


PICTURES = ("/frame.png", "/frame.epdgz", "/screen/1920x1080.png")


def test_the_token_is_made_one_time_and_only_the_owner_can_read_it(tmp_path):
    a = Access(tmp_path)
    file = tmp_path / "access-token.txt"
    assert len(a.token) == 43 and Access(tmp_path).token == a.token and stat.S_IMODE(file.stat().st_mode) == 0o600
    assert Access(tmp_path / "other").token != a.token
    file.write_text("short")
    assert len(Access(tmp_path).token) == 43        # a damaged token is not used


def test_without_the_setting_no_token_is_necessary(app):
    assert app.store.get().require_token is False
    assert app.ask(app.pictures, "GET", "/screen/1920x1080.png")[0] == 200
    assert app.ask(app.pictures, "GET", "/screen/1920x1080.png", headers={"Authorization": "Bearer photo"})[0] == 200


def test_the_token_is_necessary_for_all_but_health(app):
    app.store.update({"require_token": True})
    token = app.service.access.token
    for path in (*PICTURES, "/", "/not-there"):
        status, h, body = app.ask(app.pictures, "GET", path)
        assert status == 401 and h["WWW-Authenticate"] == "Bearer" and token.encode() not in body
    for bad in ("", "Bearer", "Bearer ", token, f"Basic {token}", f"Bearer {token}x", f"Bearer {token[:-1]}", "Bearer \xe9"):
        assert app.ask(app.pictures, "GET", "/frame.png", headers={"Authorization": bad})[0] == 401
    assert app.ask(app.pictures, "HEAD", "/frame.png")[0] == 401
    assert app.ask(app.pictures, "GET", f"/frame.png?token={token}")[0] == 401
    assert app.ask(app.pictures, "GET", "/health")[0] == 200
    good = {"Authorization": f"Bearer {token}"}             # as main/server_request.c of the firmware sends it
    assert [app.ask(app.pictures, "GET", p, headers=good)[0] for p in PICTURES] == [200, 200, 200]
    assert app.ask(app.settings, "GET", "/")[0] == 200      # the settings page does not use the token


def test_a_request_without_the_token_makes_no_frame_and_takes_no_schedule(app):
    app.store.update({"require_token": True, "push_schedule": True})
    fw = {"X-Firmware-Version": "v2", "X-Battery-Percentage": "50", "X-Config-Last-Updated": "1"}
    assert "X-Config-Payload" not in app.ask(app.pictures, "GET", "/frame.png", headers=fw)[1]
    assert app.service.frames.list() == [] and app.service.frame_status == {}
    real = {**fw, "Authorization": f"Bearer {app.service.access.token}"}
    assert app.ask(app.pictures, "GET", "/frame.png", headers=real)[1]["X-Config-Payload"]
    assert app.service.frame_status["token"] is True


def test_the_page_gets_the_token_and_the_log_does_not(app, capsys):
    j = json.loads(app.ask(app.settings, "GET", "/api/access")[2])
    assert j == {"token": app.service.access.token, "required": False}
    assert json.loads(app.post("/api/settings", {"require_token": True})[2])["settings"]["require_token"] is True
    assert app.store.get().ldbws_key == "" and app.store.get().stations == ["KGX", "STP"]
    app.ask(app.pictures, "GET", f"/health?x={j['token']}")
    app.settings.ingress_only = True
    assert app.ask(app.settings, "GET", "/api/access")[0] == 403
    assert j["token"] not in capsys.readouterr().out


def test_no_control_characters_in_the_log(app, capsys):
    with socket.create_connection(("127.0.0.1", app.pictures.server_port)) as s:
        s.sendall(b"GET /a\x1b[31mred\x9b?secret\x1cmore HTTP/1.1\r\nHost: a\r\nConnection: close\r\n\r\n")
        while s.recv(4096):
            pass
    out = capsys.readouterr().out
    assert "\x1b" not in out and "\x9b" not in out and "\\x1b[31mred" in out and "secret" not in out and "more" not in out


def test_one_address_cannot_use_all_the_connections(app):
    app.pictures.limits = (4, 2)
    port = app.pictures.server_port
    held = [socket.create_connection(("127.0.0.1", port)) for _ in range(2)]
    for _ in range(100):
        if app.pictures._open.total() == 2:
            break
        time.sleep(0.02)
    with pytest.raises((OSError, http.client.HTTPException)):
        app.ask(app.pictures, "GET", "/health")
    for s in held:
        s.close()
    for _ in range(100):
        if not app.pictures._open:
            break
        time.sleep(0.02)
    assert app.ask(app.pictures, "GET", "/health")[0] == 200


def test_one_bad_setting_does_not_reset_the_others(tmp_path):
    good = {"title": "A", "when": "2027-01-01T10:15", "place": "", "kind": "steam"}
    saved = {"ldbws_key": SECRET, "stations": ["EUS"], "start_hour": 22, "end_hour": 23, "window_minutes": 999, "layout": "gone",
             "manual_specials": [good, {"title": ""}], "from_a_later_version": 1}
    file = tmp_path / "settings.json"
    file.write_text(json.dumps(saved))
    store = Store(tmp_path)
    s = store.get()
    assert (s.ldbws_key, s.stations, s.start_hour, s.end_hour) == (SECRET, ["EUS"], 22, 23)
    assert s.window_minutes == AppSettings().window_minutes and s.layout == "classic" and s.manual_specials == [good]
    assert sorted(store.problems) == ["layout", "manual_specials", "window_minutes"]
    assert json.loads((tmp_path / "settings.bad").read_text()) == saved
    assert stat.S_IMODE((tmp_path / "settings.bad").stat().st_mode) == 0o600
    assert Store(tmp_path).get() == s                       # a second start gives the same settings
    store.update({})
    assert store.problems == [] and Store(tmp_path).problems == [] and Store(tmp_path).get() == s


@pytest.mark.parametrize("hours", [{"start_hour": 23, "end_hour": 6}, {"start_hour": "x", "end_hour": 12}])
def test_bad_hours_do_not_reset_the_others(tmp_path, hours):
    (tmp_path / "settings.json").write_text(json.dumps({"stations": ["EUS"], **hours}))
    s = Store(tmp_path).get()
    assert s.stations == ["EUS"] and s.start_hour < s.end_hour


def test_a_stop_during_a_write_keeps_the_old_file(tmp_path, monkeypatch):
    file = tmp_path / "frames.json"
    files.write_safe(file, "old")

    def stop(*a):
        raise OSError
    monkeypatch.setattr(files.os, "replace", stop)
    with pytest.raises(OSError):
        files.write_safe(file, "new")
    assert file.read_text() == "old" and [p.name for p in tmp_path.iterdir()] == ["frames.json"]
    assert stat.S_IMODE(file.stat().st_mode) == 0o600


FRAME = {"X-Firmware-Version": "v2.27.0", "X-Display-Width": "1200", "X-Display-Height": "1600", "X-Display-Type": "spectra6"}


def at(app, *hour_minute):
    app.service.clock = lambda: NOW.replace(hour=hour_minute[0], minute=hour_minute[1])


@pytest.mark.parametrize("trigger", ["rotate_button", "api"])
def test_a_person_who_presses_the_button_gets_a_different_train(app, trigger):
    def ask(trigger, tag=""):
        return app.ask(app.pictures, "GET", "/frame.png", headers={**FRAME, "X-Rotation-Trigger": trigger, "If-None-Match": tag})
    big = lambda: app.service._facts["big"][-1]
    at(app, 15, 0)
    _, h, _ = ask("schedule")
    first = big()
    at(app, 15, 7)
    assert ask("schedule", h["ETag"])[0] == 304             # no button: the panel does not refresh
    status, h2, body = ask(trigger, h["ETag"])
    assert status == 200 and body[:4] == b"\x89PNG" and h2["ETag"] != h["ETag"]
    assert big()[0].endswith("15:07") and big()[1] != first[1]
    calls = app.calls
    assert ask(trigger, h2["ETag"])[0] == 304               # one picture for each minute, also after a retry
    assert app.calls == calls
    at(app, 15, 8)
    assert ask(trigger, h2["ETag"])[0] == 200
    at(app, 15, 15)
    assert ask("schedule", h2["ETag"])[0] == 200            # the schedule continues


def test_the_button_does_not_change_the_night_picture(app):
    at(app, 22, 0)
    _, h, _ = app.ask(app.pictures, "GET", "/frame.png", headers=FRAME)
    at(app, 22, 7)
    again = {**FRAME, "X-Rotation-Trigger": "rotate_button", "If-None-Match": h["ETag"]}
    assert app.ask(app.pictures, "GET", "/frame.png", headers=again)[0] == 304


def test_the_trains_have_one_name_in_the_storage_of_the_frame(app):
    # The firmware takes 1 to 64 of these characters (main/download_name.c).
    ids = {app.ask(app.pictures, "GET", p, headers=FRAME)[1]["X-Image-Id"] for p in ("/frame.png", "/frame.epdgz")}
    assert ids == {"train-frame"}
    assert app.ask(app.pictures, "GET", "/screen/1920x1080.png")[1]["X-Image-Id"] is None


@pytest.mark.parametrize("interval,hour,minute,off", [
    (15, 5, 58, False), (15, 6, 0, False), (15, 15, 1, False), (15, 15, 10, True), (15, 21, 1, False), (15, 21, 15, True),
    (15, 5, 30, True), (15, 23, 0, True), (60, 15, 15, False), (60, 15, 25, True), (60, 14, 58, False)])
def test_off_schedule(interval, hour, minute, off):
    s = AppSettings(interval_minutes=interval, start_hour=6, end_hour=21)
    assert off_schedule(s, datetime(2027, 1, 4, hour, minute)) is off


def test_the_page_says_what_is_not_correct_on_the_frame(app):
    kept, keep = threading.Event(), app.service.keep_picture

    def keep_and_tell(*args):               # the server keeps the report after it sends the picture
        keep(*args)
        kept.set()
    app.service.keep_picture = keep_and_tell

    def advice(**headers):
        kept.clear()
        app.ask(app.pictures, "GET", "/frame.png", headers={**FRAME, **{k.replace("_", "-"): v for k, v in headers.items()}})
        assert kept.wait(20)
        return json.loads(app.ask(app.settings, "GET", "/api/frames")[2])["frames"][0]["advice"]
    at(app, 15, 10)
    assert advice(X_Rotation_Trigger="rotate_button") == []
    assert "at 15:10" in advice(X_Rotation_Trigger="schedule")[0]
    at(app, 15, 0)
    assert advice(X_Rotation_Trigger="schedule") == []
    assert advice(X_Display_Width="800", X_Display_Height="480", X_Display_Type="bw") == []
    assert "does not know this panel" in advice(X_Display_Width="640", X_Display_Height="480")[0]
    assert "does not know this panel" in advice(X_Display_Type="gc16")[0]


def test_the_page_has_the_rules_for_the_frame(app):
    _, _, body = app.post("/api/settings", {"start_hour": 7, "end_hour": 20, "interval_minutes": 30})
    assert json.loads(body)["rules"] == ["*/30 7-19 *", "0 20 *"]


def test_the_a4_print(app):
    status, h, body = app.post("/api/preview", {"kind": "a4"})
    assert status == 200 and h["Content-Type"] == "image/png" and Image.open(io.BytesIO(body)).size == (2480, 3508)
    status, h, body = app.post("/api/preview", {"kind": "a4pdf"})
    assert status == 200 and h["Content-Type"] == "application/pdf" and body.startswith(b"%PDF")
