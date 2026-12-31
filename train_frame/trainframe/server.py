"""Two web servers in one process.

Pictures (port 8765): open to the home network, read only, no settings, no keys. If the
setting "require_token" is on, only a request with the access token gets a picture.
Settings (port 8099): only for Home Assistant ingress. It refuses all other
addresses, and the add-on does not publish the port. Without Home Assistant it
listens only on this computer.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import signal
import threading
from collections import Counter
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from . import panels, render
from .categories import CATEGORIES, examples
from .render.styles.orange_side.inks import BACKGROUNDS
from .service import Service
from .schedule import cron_rules
from .settings import INTERVALS, LAYOUTS, MAX_STATIONS, MAX_WATCH, STATION_CODE, SettingsError, Store, merge, public, redact

INGRESS_PROXY = "172.30.32.2"      # the only address that Home Assistant ingress uses


def app_version() -> str:
    """The version of the app: from the image (Dockerfile), or from config.yaml when it runs from the source."""
    if version := os.environ.get("TRAIN_FRAME_VERSION", "").strip():
        return version
    try:
        found = re.search(r'^version:\s*"?([\w.]+)', (Path(__file__).parents[1] / "config.yaml").read_text(), re.M)
    except OSError:
        return "unknown"
    return found[1] if found else "unknown"


PAGE = (Path(__file__).parent / "web" / "index.html").read_bytes().replace(b"__VERSION__", app_version().encode())
FRAME_FORMATS = {"/frame.png": ("png", "image/png"), "/frame.epdgz": ("epdgz", "application/x-epdgz")}
PRESSED = ("rotate_button", "api")      # X-Rotation-Trigger: a person asks for a new picture now
MAX_BODY = 200_000
MAX_CONNECTIONS, MAX_FROM_ONE = 32, 8       # of the picture port: in total, and from one address


def etag_matches(header: str | None, tag: str) -> bool:
    if not header:
        return False
    items = [t.strip().removeprefix("W/") for t in header.split(",")]
    return "*" in items or tag in items


def for_log(text: str) -> str:
    """Without the query and without control characters, which can change what a terminal shows."""
    text = re.sub(r"\?[^ \"]*", "?...", text[:300])
    return "".join(c if c.isprintable() else f"\\x{ord(c):02x}" for c in text)


class Handler(BaseHTTPRequestHandler):
    server_version = "TrainFrame"
    sys_version = ""
    protocol_version = "HTTP/1.1"
    timeout = 60

    @property
    def service(self) -> Service:
        return self.server.service

    def log_message(self, fmt, *args):
        print(f"{datetime.now():%Y-%m-%d %H:%M:%S} {self.server.label}: {for_log(fmt % args)}", flush=True)

    def reply(self, status, body=b"", ctype="text/plain; charset=utf-8", headers=None):
        self.send_response(status)
        if status != 304:
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD" and status != 304:
            self.wfile.write(body)

    def run(self, work):
        try:
            work()
        except (BrokenPipeError, ConnectionResetError, TimeoutError):
            self.close_connection = True
        except Exception as e:
            print(f"{self.server.label}: {type(e).__name__} on {for_log(urlsplit(self.path).path)}", flush=True)
            self.close_connection = True
            try:
                self.reply(500, b"The server had an error. Look at the log.\n")
            except OSError:
                pass


class PictureHandler(Handler):
    def do_GET(self):
        self.run(self._get)

    do_HEAD = do_GET

    def _get(self):
        path = urlsplit(self.path).path
        extra = {}
        if path == "/health":           # the watchdog of Home Assistant has no token
            return self.reply(200, b"ok\n")
        # One check for all the other addresses, so that a new one cannot miss it.
        if self.service.store.get().require_token and not self.service.access.matches(self.headers.get("Authorization")):
            return self.reply(401, b"The access token is missing or not correct\n", headers={"WWW-Authenticate": "Bearer"})
        if path in FRAME_FORMATS:
            fmt, ctype = FRAME_FORMATS[path]
            known = panels.asked(self.headers, urlsplit(self.path).query)       # only the sizes of the list
            panel = known or panels.DEFAULT
            battery = self.service.saw_frame(self.headers, known)
            if self.headers.get("X-Display-Width") and not known:
                size = " ".join(str(self.headers.get(f"X-Display-{k}"))[:20] for k in ("Width", "Height", "Type"))
                print(for_log(f"pictures: the panel of the frame is not known: {size}"), flush=True)
            if photo := self.service.photo(self.headers):
                body, ctype, extra = photo
                extra["Cache-Control"] = "no-cache"
                extra["ETag"] = tag = f'"photo-{hashlib.sha256(body).hexdigest()[:24]}"'
                same = etag_matches(self.headers.get("If-None-Match"), tag)     # then the panel does not refresh
                self.reply(304 if same else 200, body, ctype, extra)
                if self.command == "GET" and ctype.startswith("image/"):
                    self.service.keep_picture(self.client_address[0], self.headers, tag, body, panel=panel)
                return
            press = self.headers.get("X-Rotation-Trigger") in PRESSED
            tag, make = self.service.frame(fmt, battery, press=press, panel=panel)
            is_frame = True
            # If the frame saves its downloads, it saves only one picture with this name. Without it, the trains
            # fill the storage of the frame, and then it cannot get a picture.
            extra["X-Image-Id"] = "train-frame"
        elif m := re.fullmatch(r"/screen/(\d{3,4})x(\d{3,4})\.png", path):
            size = (int(m[1]), int(m[2]))
            if size not in render.SCREENS:
                return self.reply(404, b"This picture size is not available\n")
            tag, make = self.service.screen(*size)
            ctype, is_frame, press, panel = "image/png", False, False, panels.DEFAULT
        else:
            return self.reply(404, b"Pictures: /frame.png, /frame.epdgz, /screen/1920x1080.png, /screen/1080x1920.png, "
                                   b"/screen/2560x1440.png, /screen/1440x2560.png\n")
        extra["ETag"] = tag
        extra["Cache-Control"] = "no-cache"
        if etag_matches(self.headers.get("If-None-Match"), tag):
            self.reply(304, headers=extra)
            if is_frame and self.command == "GET":
                self.service.keep_picture(self.client_address[0], self.headers, tag, None, press, panel)
            return
        body = make()
        if is_frame and self.command == "GET" and (payload := self.service.schedule_push(self.headers)):
            extra["X-Config-Payload"] = payload
        self.reply(200, body, ctype, extra)
        if is_frame and self.command == "GET":
            self.service.keep_picture(self.client_address[0], self.headers, tag, body if ctype == "image/png" else None,
                                      press, panel)


class SettingsHandler(Handler):
    def allowed(self) -> bool:
        if self.server.ingress_only:
            return self.client_address[0] == INGRESS_PROXY
        host = (self.headers.get("Host") or "").rsplit(":", 1)[0]     # stops DNS rebinding
        return self.client_address[0] == "127.0.0.1" and host in ("localhost", "127.0.0.1")

    def do_GET(self):
        self.run(self._get)

    def do_POST(self):
        self.run(self._post)

    def json(self, status, value):
        self.reply(status, json.dumps(value).encode(), "application/json", {"Cache-Control": "no-store"})

    def _get(self):
        if not self.allowed():
            return self.reply(403, b"Open this page from Home Assistant\n")
        path = "/" + urlsplit(self.path).path.strip("/")
        if path == "/":
            return self.reply(200, PAGE, "text/html; charset=utf-8", {
                "Cache-Control": "no-store", "Referrer-Policy": "no-referrer",
                "Content-Security-Policy": "default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; "
                                           "img-src blob: data:; connect-src 'self'; form-action 'none'; base-uri 'none'"})
        if path == "/api/settings":
            return self.json(200, self.state())
        if path == "/api/access":
            return self.json(200, {"token": self.service.access.token, "required": self.service.store.get().require_token})
        if path == "/api/frames":
            return self.json(200, {"frames": self.service.frames.list()})
        if path == "/api/frame-picture":
            key = parse_qs(urlsplit(self.path).query).get("id", [""])[0]
            if body := self.service.frames.picture(key):
                return self.reply(200, body, "image/png", {"Cache-Control": "no-store"})
        self.reply(404, b"Not found\n")

    def state(self):
        return {
            "settings": public(self.service.store.get()),
            "choices": {
                "styles": {k: getattr(v, "LABEL", k) for k, v in render.STYLES.items()},
                "backgrounds": list(BACKGROUNDS), "intervals": INTERVALS,
                "screens": [f"{w}x{h}" for w, h in render.SCREENS],
                "panels": {k: p.label for k, p in panels.PANELS.items()},
                "art": examples(render.art.all_trains()), "max_stations": MAX_STATIONS, "max_watch": MAX_WATCH, "layouts": LAYOUTS, "categories": CATEGORIES,
            },
            "frame": self.service.frame_status,
            "station_names": self.service.station_names(),
            "rules": cron_rules(self.service.store.get()),
            "problems": self.service.store.problems,
        }

    def _post(self):
        if not self.allowed():
            self.close_connection = True
            return self.reply(403, b"Open this page from Home Assistant\n")
        # A page on another site cannot send this header, so it cannot change the settings.
        if self.headers.get("X-Train-Frame") != "1":
            self.close_connection = True
            return self.reply(403, b"Missing header\n")
        try:
            n = int(self.headers.get("Content-Length", ""))
        except ValueError:
            n = -1
        if not 0 <= n <= MAX_BODY:
            self.close_connection = True
            return self.reply(413, b"The request is too large\n")
        path = "/" + urlsplit(self.path).path.strip("/")
        store = self.service.store
        try:
            data = json.loads(self.rfile.read(n) or b"{}")
            if not isinstance(data, dict):
                raise SettingsError("The request is not valid")
            if path == "/api/settings":
                store.update(data)
                return self.json(200, self.state())
            if path == "/api/frames":
                key = str(data.get("id", ""))
                frames = self.service.frames
                done = frames.remove(key) if data.get("remove") else frames.rename(key, data.get("name", ""))
                if not done:
                    raise SettingsError("This frame is not in the list")
                return self.json(200, {"frames": frames.list()})
            if path == "/api/station-search":
                return self.json(200, {"stations": self.service.search_stations(str(data.get("q", ""))[:40])})
            if path == "/api/destinations":
                codes = [c for c in data.get("stations") or [] if isinstance(c, str) and re.fullmatch(STATION_CODE, c)]
                return self.json(200, {"destinations": self.service.destinations(codes[:MAX_STATIONS]) if codes else {}})
            if path == "/api/preview":
                s = merge(store.get(), data.get("settings") or {})
                kind, art = data.get("kind", "frame"), data.get("art") or None
                sizes = {f"{w}x{h}" for w, h in render.SCREENS} | set(panels.PANELS) | {"a4", "a4pdf"}
                if (kind != "frame" and kind not in sizes) or (art and not render.art.drawing(art)):
                    raise SettingsError("This preview is not available")
                return self.reply(200, self.service.preview(s, kind, art), "application/pdf" if kind == "a4pdf" else "image/png",
                                  {"Cache-Control": "no-store"})
            if path == "/api/check":
                from .data import rtt_report
                s = store.get()
                snap = self.service.snapshot(s, self.service.clock())
                return self.json(200, {"error": redact(snap.error, s) if snap.error else None, "demo": snap.demo,
                                       "departures": len(snap.departures), "source": snap.source, "special": snap.special and snap.special.title,
                                       "rtt": rtt_report(s, snap.stations) if s.show_special or "special" in s.boxes else None})
        except SettingsError as e:
            return self.json(400, {"error": str(e)})
        except ValueError:
            return self.json(400, {"error": "The request is not valid"})
        self.reply(404, b"Not found\n")

class Server(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, address, handler, service, label, ingress_only=True,
                 limits=None):
        super().__init__(address, handler)
        self.limits = limits            # (connections in total, connections from one address), or None
        self._open: Counter[str] = Counter()
        self._open_lock = threading.Lock()
        self.service, self.label = service, label
        self.ingress_only = ingress_only

    def process_request(self, request, client_address):
        with self._open_lock:
            full = self.limits and (self._open.total() >= self.limits[0] or self._open[client_address[0]] >= self.limits[1])
            if not full:
                self._open[client_address[0]] += 1
        if full:
            return self.shutdown_request(request)
        try:
            super().process_request(request, client_address)
        except BaseException:           # the thread did not start
            self._closed(client_address)
            raise

    def process_request_thread(self, request, client_address):
        try:
            super().process_request_thread(request, client_address)
        finally:
            self._closed(client_address)

    def _closed(self, client_address):
        with self._open_lock:
            self._open[client_address[0]] -= 1
            if self._open[client_address[0]] <= 0:
                del self._open[client_address[0]]


def main():
    data_dir = os.environ.get("TRAINFRAME_DATA", "./local-data")
    os.environ.setdefault("TRAINFRAME_CACHE_DIR", data_dir)
    ingress = os.environ.get("TRAINFRAME_INGRESS") == "1"
    service = Service(Store(data_dir))
    pictures = Server(("0.0.0.0", int(os.environ.get("TRAINFRAME_PORT", 8765))), PictureHandler, service, "pictures",
                      limits=(MAX_CONNECTIONS, MAX_FROM_ONE))
    settings = Server(("0.0.0.0" if ingress else "127.0.0.1", int(os.environ.get("TRAINFRAME_SETTINGS_PORT", 8099))),
                      SettingsHandler, service, "settings", ingress)
    print(f"Pictures: port {pictures.server_port}. Settings: port {settings.server_port} "
          f"({'Home Assistant only' if ingress else 'this computer only'}).", flush=True)
    stop = threading.Event()
    for s in (signal.SIGTERM, signal.SIGINT):
        signal.signal(s, lambda *_: stop.set())
    for s in (pictures, settings):
        threading.Thread(target=s.serve_forever, daemon=True).start()
    threading.Thread(target=service.keep_ready, args=(stop,), daemon=True).start()
    stop.wait()
    for s in (pictures, settings):
        s.shutdown()
