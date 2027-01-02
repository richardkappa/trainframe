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

from . import frame_types, panels, render
from .categories import CATEGORIES, examples
from .frames import FRAME_ID
from .render.styles.orange_side.inks import BACKGROUNDS
from .service import Service
from .schedule import cron_rules
from .settings import INTERVALS, LAYOUTS, MAX_STATIONS, MAX_WATCH, SHARED, STATION_CODE, SettingsError, Store, merge, public, redact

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
        own = re.fullmatch(rf"/frame/({FRAME_ID})\.(png|epdgz)", path)
        address = self.client_address[0]
        who = self.service.frames.find(own[1]) if own else self.service.frames.by_address(address) if path in FRAME_FORMATS else ""
        kind = self.service.frames.get(who or "").get("kind")
        if kind not in ("eink", "screen"):      # an A4 print is only in Home Assistant
            who = None
        # One check for all the other addresses, so that a new one cannot miss it. The token of a frame is only for its
        # own address; all the others need the first token.
        access = self.service.access_of(who if own and who else "")
        if self.service.store.get().require_token and not access.matches(self.headers.get("Authorization")):
            return self.reply(401, b"The access token is missing or not correct\n", headers={"WWW-Authenticate": "Bearer"})
        if who is None or (own and kind == "screen" and own[2] != "png"):
            return self.reply(404, b"This frame is not in the list\n")
        if own and kind == "eink":
            path = f"/frame.{own[2]}"
        if path in FRAME_FORMATS:
            fmt, ctype = FRAME_FORMATS[path]
            known = panels.asked(self.headers, urlsplit(self.path).query)       # only the sizes of the list
            panel = known or self.service.frames.chosen(who)
            battery = self.service.saw_frame(self.headers, known, who, access)
            if self.headers.get("X-Display-Width") and not known:
                size = " ".join(str(self.headers.get(f"X-Display-{k}"))[:20] for k in ("Width", "Height", "Type"))
                print(for_log(f"pictures: the panel of the frame is not known: {size}"), flush=True)
            if photo := self.service.photo(self.headers, who):
                body, ctype, extra = photo
                extra["Cache-Control"] = "no-cache"
                extra["ETag"] = tag = f'"photo-{hashlib.sha256(body).hexdigest()[:24]}"'
                same = etag_matches(self.headers.get("If-None-Match"), tag)     # then the panel does not refresh
                self.reply(304 if same else 200, body, ctype, extra)
                if self.command == "GET" and ctype.startswith("image/"):
                    self.service.keep_picture(address, self.headers, tag, body, False, panel, who, not own)
                return
            press = self.headers.get("X-Rotation-Trigger") in PRESSED
            tag, make = self.service.frame(fmt, battery, press=press, panel=panel, who=who)
            is_frame = True
            # If the frame saves its downloads, it saves only one picture with this name. Without it, the trains
            # fill the storage of the frame, and then it cannot get a picture.
            extra["X-Image-Id"] = "train-frame"
        elif own:
            tag, make = self.service.screen(*self.service.frames.screen(who), who=who)
            ctype, is_frame, press, panel = "image/png", False, False, panels.DEFAULT
            if self.command == "GET":
                self.service.frames.touch(who, self.service.clock().strftime("%Y-%m-%d %H:%M"))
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
                self.service.keep_picture(address, self.headers, tag, None, press, panel, who, not own)
            return
        body = make()
        if is_frame and self.command == "GET" and (payload := self.service.schedule_push(self.headers, who, address)):
            extra["X-Config-Payload"] = payload
        self.reply(200, body, ctype, extra)
        if is_frame and self.command == "GET":
            self.service.keep_picture(address, self.headers, tag, body if ctype == "image/png" else None,
                                      press, panel, who, not own)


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
        key = parse_qs(urlsplit(self.path).query).get("id", [self.service.frames.main])[0]
        who = self.service.frames.find(key)
        if path == "/api/frames":
            return self.json(200, self.frames())
        if who is None:
            return self.reply(404, b"This frame is not in the list\n")
        if path == "/api/settings":
            return self.json(200, self.state(who))
        if path == "/api/access":
            return self.json(200, {"token": self.service.access_of(who).token, "required": self.service.store.get().require_token})
        if path == "/api/frame-picture" and (body := self.service.card(key)):
            return self.reply(200, body, "image/png", {"Cache-Control": "no-store"})
        # A usual address, not a "blob:" one: the phone app of Home Assistant can refuse to save those.
        if path in ("/api/print.pdf", "/api/print.png") and self.service.frames.get(who)["kind"] == "a4":
            pdf = path.endswith("pdf")
            how = "attachment" if parse_qs(urlsplit(self.path).query).get("save") else "inline"
            return self.reply(200, self.service.print_a4(who, pdf), "application/pdf" if pdf else "image/png", {
                "Cache-Control": "no-store", "Content-Disposition": f'{how}; filename="train-frame-A4.{path[-3:]}"'})
        self.reply(404, b"Not found\n")

    def frames(self) -> dict:
        frames = self.service.frames
        return {"frames": frames.list(), "types": frame_types.choices(), "home": self.service.store.get().home_address,
                "seen_home": frames.host(), "rtt_stations": self.rtt_stations()}

    def rtt_stations(self) -> int:
        """How many stations all the frames together ask Realtime Trains for (it permits 10 requests each minute)."""
        service, main = self.service, self.service.store.get()
        if not main.rtt_token or main.demo:
            return 0
        shown = [] if service.frames.get().get("hidden") else [service.store]
        return len({c for s in [*shown, *list(service.stores.values())] for c in [*s.get().stations[:4], *s.get().special_stations]})

    def state(self, who: str = ""):
        s = self.service.store_of(who).get()
        return {
            "settings": public(s), "shared": SHARED,
            "choices": {
                "styles": {k: getattr(v, "LABEL", k) for k, v in render.STYLES.items()},
                "backgrounds": list(BACKGROUNDS), "intervals": INTERVALS,
                "screens": [f"{w}x{h}" for w, h in render.SCREENS],
                "panels": {k: p.label for k, p in panels.PANELS.items()},
                "art": examples(render.art.all_trains()), "max_stations": MAX_STATIONS, "max_watch": MAX_WATCH, "layouts": LAYOUTS, "categories": CATEGORIES,
            },
            "station_names": self.service.station_names(),
            "rules": cron_rules(s),
            "problems": sorted({*self.service.store.problems, *self.service.store_of(who).problems}),
        }

    def who(self, data: dict) -> str:
        """Take the id of the frame out of the request. Without one, the request is for the main frame."""
        who = self.service.frames.find(str(data.pop("frame", self.service.frames.main)))
        if who is None:
            raise SettingsError("This frame is not in the list")
        return who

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
                who = self.who(data)
                self.service.store_of(who).update(data)
                return self.json(200, self.state(who))
            if path == "/api/frames":
                if data.get("add"):
                    return self.json(200, {"id": self.service.add_frame(data), **self.frames()})
                key = str(data.get("id", ""))
                if not (self.service.remove_frame(key) if data.get("remove") else self.service.frames.change(key, data)):
                    raise SettingsError("This frame is not in the list")
                return self.json(200, self.frames())
            if path == "/api/station-search":
                return self.json(200, {"stations": self.service.search_stations(str(data.get("q", ""))[:40])})
            if path == "/api/destinations":
                codes = [c for c in data.get("stations") or [] if isinstance(c, str) and re.fullmatch(STATION_CODE, c)]
                return self.json(200, {"destinations": self.service.destinations(codes[:MAX_STATIONS]) if codes else {}})
            if path == "/api/preview":
                who = self.who(data)
                s = merge(self.service.store_of(who).get(), data.get("settings") or {})
                kind, art = data.get("kind", "frame"), data.get("art") or None
                sizes = {f"{w}x{h}" for w, h in render.SCREENS} | set(panels.PANELS)
                if (kind != "frame" and kind not in sizes) or (art and not render.art.drawing(art)):
                    raise SettingsError("This preview is not available")
                return self.reply(200, self.service.preview(s, kind, art, who), "image/png", {"Cache-Control": "no-store"})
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
