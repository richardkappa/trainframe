import http.client
import threading
import time
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from stub import NOW, STOP, make_snapshot

from trainframe import photos, server
from trainframe.service import Service
from trainframe.settings import AppSettings, SettingsError, Store, merge

ROW = {"days": "weekdays", "from": "09:00", "to": "15:00"}
MONDAY, SATURDAY = datetime(2027, 1, 4), datetime(2027, 1, 9)


@pytest.mark.parametrize("day,hour,minute,yes", [
    (MONDAY, 8, 30, False), (MONDAY, 9, 0, True), (MONDAY, 12, 0, True), (MONDAY, 15, 0, False), (SATURDAY, 12, 0, False)])
def test_photo_time(day, hour, minute, yes):
    assert photos.photo_time([ROW], day.replace(hour=hour, minute=minute)) is yes


def test_past_midnight():
    row = [{"days": "weekends", "from": "22:00", "to": "07:00"}]
    assert photos.photo_time(row, SATURDAY.replace(hour=23))
    assert photos.photo_time(row, datetime(2027, 1, 11, 6))          # Monday morning after Sunday
    assert not photos.photo_time(row, SATURDAY.replace(hour=6))      # Saturday morning after Friday


def test_settings_check():
    s = merge(AppSettings(), {"photo_url": "http://photos.example/image", "photo_times": [ROW]})
    assert s.photo_times == [ROW]
    for bad in ({"photo_url": "file:///etc/passwd"}, {"photo_times": [{**ROW, "to": "25:00"}]},
                {"photo_times": [{**ROW, "to": "09:00"}]}, {"photo_times": [{**ROW, "days": "x"}]}):
        with pytest.raises(SettingsError):
            merge(AppSettings(), bad)


PNG = b"\x89PNG\r\n\x1a\n picture"


class PhotoServer:
    """`answer(handler)` writes the answer. `seen` has the headers of each request."""

    def __init__(self, answer):
        self.seen = seen = []

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                seen.append(dict(self.headers))
                try:
                    answer(self)
                except OSError:         # the app closed the connection
                    pass

            def log_message(self, *a):
                pass
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.server.daemon_threads = True
        self.url = f"http://127.0.0.1:{self.server.server_port}/image"
        threading.Thread(target=self.server.serve_forever, args=(STOP,), daemon=True).start()


@pytest.fixture
def photo_server():
    made = []

    def start(answer):
        made.append(PhotoServer(answer))
        return made[-1]
    yield start
    for s in made:
        s.server.shutdown()
        s.server.server_close()


def send(body=PNG, status=200, **headers):
    def answer(h):
        h.send_response(status)
        for k, v in {"Content-Type": "image/png", **{k.replace("_", "-"): v for k, v in headers.items()}}.items():
            h.send_header(k, v)
        h.end_headers()
        h.wfile.write(body)
    return answer


FRAME = {"X-Display-Width": "1200", "Authorization": "Bearer FRAME", "X-Forwarded-For": "a", "Cookie": "c",
         "X-Config-Last-Updated": "1", "X-Config-Format": "2"}


def test_fetch_sends_the_headers_of_the_frame(photo_server):
    s = photo_server(send())
    assert photos.fetch(s.url, FRAME) == (PNG, "image/png", {})
    got = s.seen[0]
    assert got["X-Display-Width"] == "1200" and got["Authorization"] == "Bearer FRAME"
    assert not {"X-Forwarded-For", "Cookie", "X-Config-Last-Updated", "X-Config-Format"} & set(got)
    photos.fetch(s.url, FRAME, "PHOTO")
    assert s.seen[1]["Authorization"] == "Bearer PHOTO"


@pytest.mark.parametrize("status", [301, 302, 303, 307, 308])
def test_a_redirect_is_not_followed(photo_server, status):
    other = photo_server(send())
    first = photo_server(send(b"", status, Location=other.url))
    assert photos.fetch(first.url, FRAME) is None
    assert len(first.seen) == 1 and other.seen == []


def test_the_photo_server_cannot_change_the_frame(photo_server):
    extra = dict(X_Config_Payload="{}", X_Thumbnail_URL="http://a.example/", X_Post_Rotate_Wait_Sec="9", Set_Cookie="a=b")
    assert photos.fetch(photo_server(send(X_Image_Id="photo_1-a", **extra)).url, {})[2] == {"X-Image-Id": "photo_1-a"}
    assert photos.fetch(photo_server(send(X_Image_Id="../a", **extra)).url, {})[2] == {}


@pytest.mark.parametrize("body,ctype,good", [
    (b"\xff\xd8\xff\xe0 jpeg", "image/jpeg", True), (b"BM bitmap", "image/bmp", True),
    (b"\x1f\x8b frame", "application/x-epdgz", True), (b"<html>", "text/html", False), (b"{}", "application/json", False),
    (b"<svg/>", "image/svg+xml", False), (b"<html>", "image/png", False), (PNG, "text/plain", False), (b"", "image/png", False)])
def test_only_pictures_are_accepted(photo_server, body, ctype, good):
    assert bool(photos.fetch(photo_server(send(body, Content_Type=ctype)).url, {})) is good


def test_an_error_an_incomplete_or_a_large_picture_gives_none(photo_server, monkeypatch):
    assert photos.fetch(photo_server(send(status=404)).url, {}) is None
    assert photos.fetch(photo_server(send(Content_Length="999")).url, {}) is None
    monkeypatch.setattr(photos, "MAX_BYTES", 10)
    assert photos.fetch(photo_server(send()).url, {}) is None


@pytest.mark.parametrize("slow_headers", [False, True])
def test_the_time_limit_is_for_all_of_the_photo(photo_server, slow_headers):
    def answer(h):
        if not slow_headers:
            send(PNG)(h)
        else:
            h.wfile.write(b"HTTP/1.1 200 OK\r\nX-A: ")
        for _ in range(40):         # each byte is in time, but there are too many
            h.wfile.write(b"a")
            h.wfile.flush()
            time.sleep(0.1)
    start = time.monotonic()
    assert photos.fetch(photo_server(answer).url, {}, limit=0.6) is None
    assert time.monotonic() - start < 2


def photo_service(tmp_path, url, **settings):
    store = Store(tmp_path)
    store.update({"photo_url": url, "photo_times": [{"days": "all", "from": "00:00", "to": "23:59"}], **settings})
    return Service(store, lambda s, n: make_snapshot(), lambda: NOW)


def test_the_token_of_this_app_does_not_go_to_the_photo_server(tmp_path, photo_server):
    s = photo_server(send())
    service = photo_service(tmp_path, s.url)
    own = {"Authorization": f"Bearer {service.access.token}"}
    assert service.photo(own) and "Authorization" not in s.seen[0]
    assert service.photo({"Authorization": "Bearer PHOTO"}) and s.seen[1]["Authorization"] == "Bearer PHOTO"
    service.store.update({"require_token": True, "photo_token": "SAVED"})
    assert service.photo(own) and s.seen[2]["Authorization"] == "Bearer SAVED"
    service.store.update({"clear_keys": ["photo_token"]})
    assert service.photo({"Authorization": "Bearer OTHER"}) and "Authorization" not in s.seen[3]


def test_the_same_photo_does_not_refresh_the_panel(tmp_path, photo_server):
    body = [PNG]
    service = photo_service(tmp_path, photo_server(lambda h: send(body[0])(h)).url)
    web = server.Server(("127.0.0.1", 0), server.PictureHandler, service, "pictures")
    threading.Thread(target=web.serve_forever, args=(STOP,), daemon=True).start()

    def ask(tag=""):
        c = http.client.HTTPConnection("127.0.0.1", web.server_port, timeout=30)
        c.request("GET", "/frame.png", headers={"If-None-Match": tag})
        r = c.getresponse()
        return r.status, r.headers["ETag"], r.read()
    try:
        status, tag, got = ask()
        assert (status, got) == (200, PNG)
        assert ask(tag) == (304, tag, b"")
        body[0] = PNG + b"2"
        assert ask(tag)[0] == 200
    finally:
        web.shutdown()
        web.server_close()
