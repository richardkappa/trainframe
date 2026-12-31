"""Get the train data and make the pictures.

Each picture is for one refresh time (schedule.py). The data is read one time for each refresh, so the
picture and its ETag do not change until the next one. A thread makes the picture some minutes before
the refresh; if it is not ready, it is made when the frame asks.
"""
from __future__ import annotations

import json
import threading
import time
from collections import OrderedDict
from concurrent.futures import Future, ThreadPoolExecutor
from concurrent.futures import TimeoutError as FutureTimeout
from dataclasses import asdict, replace
from datetime import datetime, timedelta

from . import panels, render
from .access import Access
from .files import write_safe
from .frames import Frames
from .model import Snapshot
from .render.scene import LONDON
from . import photos
from .data import geo
from .data.http import DataError
from .schedule import night_of, off_schedule, picture_time, to_prepare
from .settings import LAYOUTS, AppSettings, Store

RETRY_SECONDS = 60      # after an error, look again
STOPS_TIMEOUT = 6       # for the stops of the large train; then the picture has no line of stops
KEEP_FACTS = 4
REMEMBER = timedelta(days=1)     # prepare the pictures that somebody asked for in this time
MAX_ASKED = 6            # different panels to prepare for: a limit, because all devices at home can ask
DATA_TIMEOUT = 15       # the frame stops after 30 seconds without data


def _data_provider(settings, now):
    from .data import get_snapshot
    return get_snapshot(settings, now)


def _stops_provider(settings, departure):
    from .data import calling_points
    return calling_points(settings, departure)


class Service:
    def __init__(self, store: Store, provider=_data_provider, clock=None, stops=_stops_provider):
        self.store = store
        self.stops = stops
        self._stops_lock = threading.Lock()
        self.provider = provider
        self.clock = clock or (lambda: datetime.now(LONDON))
        self._pool = ThreadPoolExecutor(4, thread_name_prefix="data")
        self._lock = threading.Lock()
        self._fact_lock = threading.Lock()
        self.frames = Frames(store.path.parent)
        self.panel = self.frames.last_panel()        # of the last frame that sent a report
        self._draw = threading.Semaphore(2)          # limits the memory in use
        self._fetch = threading.Lock()               # two requests at the same time must get the same data
        self._snaps: OrderedDict[tuple, tuple[float, Snapshot]] = OrderedDict()
        self._asked: dict[tuple, datetime] = {     # pictures to make before a refresh
            ("frame", "png", self.panel): self.clock() - 2 * REMEMBER}         # until a frame asks
        self._ready = None
        self._pictures: OrderedDict[str, bytes] = OrderedDict()
        self._making: dict[str, Future] = {}         # pictures that a thread makes now
        self.frame_status: dict = {}
        self.access = Access(store.path.parent)
        self._places_file = store.path.parent / "destinations.json"      # station -> destinations that were seen
        try:
            self._places = {str(c): [str(p) for p in v] for c, v in json.loads(self._places_file.read_text()).items()}
        except (OSError, ValueError, TypeError, AttributeError):
            self._places = {}
        self._facts_file = store.path.with_name("facts-shown.json")
        try:                    # {"377|fun": [[slot, fact], ...], "special": [[slot, name], ...], "big": [[slot, drawing], ...],
                                # "facts1": [[slot, folder], ...]}, the newest last
            self._facts = {str(k): [[str(a), str(b)] for a, b in v] for k, v in json.loads(self._facts_file.read_text()).items()}
        except (OSError, ValueError, TypeError, AttributeError):
            self._facts = {}
        self._seen_file = store.path.with_name("seen-near-home.json")
        try:                    # {drawing folder: [station code, station name]}
            self._seen = {str(k): [str(a), str(b)] for k, (a, b) in json.loads(self._seen_file.read_text()).items()}
        except (OSError, ValueError, TypeError, AttributeError):
            self._seen = {}
        self._push_file = store.path.with_name("pushed.json")
        try:
            self._pushed = dict(json.loads(self._push_file.read_text()))
        except (OSError, ValueError, TypeError):
            self._pushed = {}

    # ---- data ---------------------------------------------------------------
    def snapshot(self, settings: AppSettings, at: datetime | None = None) -> Snapshot:
        """The data for the picture of the time `at` (usual: the refresh time of now)."""
        at = at or picture_time(settings, self.clock())
        if LAYOUTS[settings.layout] and "special" in settings.boxes and not settings.show_special:
            settings = replace(settings, show_special=True)     # that setting is only for the classic layout
        key = (json.dumps(asdict(settings), sort_keys=True, default=str), at)
        with self._fetch:
            with self._lock:
                made, snap = self._snaps.get(key, (0, None))
            if snap and (not snap.error or time.monotonic() - made < RETRY_SECONDS):
                return snap
            # A picture made late in its slot gets the trains from now, not those that left since the refresh.
            start = max(at, self.clock().replace(second=0, microsecond=0))
            try:
                new = self._pool.submit(self.provider, settings, start).result(DATA_TIMEOUT)
            except FutureTimeout:
                new = Snapshot(at, error="The train data did not come in time")
            except Exception as e:          # the picture must always be made
                print(f"train data: {type(e).__name__}", flush=True)
                new = Snapshot(at, error=f"The train data failed ({type(e).__name__})")
            if snap and snap.departures and new.error and (not new.departures or new.backup and not snap.backup):
                new = snap                  # the second look was worse: keep the first
            else:
                new = replace(new, generated=self.clock())      # the real time, for "Updated"
            with self._lock:
                self._snaps[key] = (time.monotonic(), new)
                while len(self._snaps) > 4:
                    self._snaps.popitem(last=False)
        return new

    def station_names(self) -> dict[str, str]:
        """{code: name} for the selected stations and for those of the last pictures."""
        codes = list(dict.fromkeys(self.store.get().stations + self.store.get().special_stations))
        try:
            index = geo.places(codes)
        except DataError:       # TfL does not answer: the rail stations still have names
            index = geo.station_index()
        with self._lock:
            return {**{c: index[c][0] for c in codes if c in index},
                    **{s.crs: s.name for _, snap in self._snaps.values() for s in snap.stations}}

    def search_stations(self, text: str, limit: int = 6) -> list[dict]:
        """Stations and London tram stops whose name (or code) contains `text`; names that start with it first."""
        def plain(s):
            return "".join(c for c in s.casefold() if c.isalnum())
        want = plain(text)
        if len(want) < 2:
            return []
        index = dict(geo.station_index())
        try:
            from .data import tfl
            index.update(tfl.stops())
        except Exception as e:      # no tram stops now: the rail stations are still there
            print(f"station search: {type(e).__name__}", flush=True)
        found = [(code.casefold() != want, not plain(v[0]).startswith(want), v[0], code)
                 for code, v in index.items() if want in plain(v[0]) or code.casefold() == want]
        return [{"crs": code, "name": name} for *_, name, code in sorted(found)[:limit]]

    def scene(self, settings, battery=None, art=None, keep=True, at=None):
        at = at or picture_time(settings, self.clock())
        if art is None and (evening := night_of(settings, at)):
            local = {f: name for f, (crs, name) in self._seen.items() if crs in settings.stations}
            return render.build_night(evening, battery, settings.frame_margin, local)
        snap, slot = self.snapshot(settings, at), render.refresh_slot(settings, at)

        def avoid(key):         # what the picture before this one showed
            return next((v for t, v in reversed(self._facts.get(key, [])) if t < slot), "")

        self._find_stops(snap, settings, at, avoid("big"))
        if keep and art is None:
            self._remember(snap)
            self._keep_places(snap)
        with self._fact_lock:
            scene = render.build_scene(snap, settings, at, battery, art, avoid)
            shown = scene.shown()
            new = {k: v for k, v in shown.items() if all(t != slot for t, _ in self._facts.get(k, []))}
            if keep and new:
                for k, v in new.items():
                    self._facts[k] = sorted([*self._facts.get(k, []), [slot, v]])[-KEEP_FACTS:]
                try:
                    write_safe(self._facts_file, json.dumps(self._facts))
                except OSError as e:
                    print(f"cannot save facts-shown.json: {type(e).__name__}", flush=True)
        return scene

    def _find_stops(self, snap, settings, at, last) -> None:
        """Ask one time for the stops of the large train. They stay with the data, so the picture does not change."""
        if settings.big_picture == "fact":
            return
        big = render.scene.large_train(snap, settings, at, last)[0]
        if big is None or big.stops is not None or not big.ref:
            return
        with self._stops_lock:
            if big.stops is None:
                try:
                    big.stops = self._pool.submit(self.stops, settings, big).result(STOPS_TIMEOUT)
                except Exception as e:      # the picture does not need them
                    print(f"stops: {type(e).__name__}", flush=True)
                    big.stops = []

    def destinations(self, codes: list[str]) -> dict[str, list[str]]:
        """For the focus times: the destinations of each station, from now and from before."""
        settings = replace(self.store.get(), stations=codes, focus_times=[], show_special=False)
        snap = self.snapshot(settings, self.clock())
        self._keep_places(snap)
        now = {(c, p) for c, p in snap.places}
        with self._fact_lock:
            return {c: sorted({*self._places.get(c, []), *(p for code, p in now if code == c)}) for c in codes}

    def _keep_places(self, snap):
        if snap.demo:                   # the examples are not real destinations
            return
        with self._fact_lock:
            new = {c: list(v) for c, v in self._places.items()}
            for crs, place in snap.places:
                if place not in new.setdefault(crs, []) and len(new[crs]) < 60:
                    new[crs] = sorted([*new[crs], place])
            if new != self._places:
                self._places = new
                try:
                    write_safe(self._places_file, json.dumps(new))
                except OSError as e:
                    print(f"cannot save destinations.json: {type(e).__name__}", flush=True)

    def _remember(self, snap):
        """Which trains call near home, for the station names of the night picture."""
        names = {s.crs: s.name.removesuffix(" Tram Stop") for s in snap.stations}
        have = render.drawings()
        with self._fact_lock:
            new = dict(self._seen)
            for d in snap.departures:
                key = render.key_for(d.train_class, d.operator_code)
                if d.train_class and d.station_crs in names and key in have:
                    new.setdefault(have[key].folder, [d.station_crs, names[d.station_crs]])
            if new != self._seen:
                self._seen = new
                try:
                    write_safe(self._seen_file, json.dumps(new))
                except OSError as e:
                    print(f"cannot save seen-near-home.json: {type(e).__name__}", flush=True)

    # ---- pictures -----------------------------------------------------------
    def _cached(self, key: str, make, keep: bool = True) -> bytes:
        """The picture `key`. If a different thread makes it now, wait for that one: do not make it two times."""
        with self._lock:
            if key in self._pictures:
                self._pictures.move_to_end(key)
                return self._pictures[key]
            job = self._making.get(key)
            if mine := job is None:
                job = self._making[key] = Future()
        if not mine:
            return job.result()
        try:
            with self._draw:
                body = make()
        except BaseException as e:
            with self._lock:
                del self._making[key]
            job.set_exception(e)
            raise
        with self._lock:                # in one step: a new request finds the picture, or the thread that makes it
            del self._making[key]
            if keep:
                self._pictures[key] = body
                while len(self._pictures) > 12:
                    self._pictures.popitem(last=False)
        job.set_result(body)
        return body

    def _moment(self, press: bool) -> tuple[AppSettings, datetime]:
        """The settings and the time for a picture that somebody asks for now.

        `press`: a person asked for a new picture, so it gets a refresh time of its own, the current minute.
        At night there is only one picture.
        """
        s, now = self.store.get(), self.clock()
        if press and night_of(s, now) is None:
            return replace(s, interval_minutes=1), now.replace(second=0, microsecond=0)
        return s, picture_time(s, now)

    def frame(self, fmt="png", battery=None, at=None, press=False, panel=panels.DEFAULT):
        """Return (etag, function that makes the picture)."""
        s, moment = self._moment(press)
        if at is None:
            with self._lock:
                self._asked[("frame", fmt, panel)] = now = self.clock()
                old = sorted((t, k[1], k[2].name, k) for k, t in self._asked.items() if k[0] == "frame")
                for i, (t, _, _, k) in enumerate(old):
                    if now - t > REMEMBER or i < len(old) - MAX_ASKED:
                        del self._asked[k]
        at = at or moment
        scene = self.scene(s, battery, at=at)
        tag = render.etag(scene, s.style, f"frame-{fmt}" + ("" if panel == panels.DEFAULT else f"-{panel.name}"))
        # The battery number is not in the key: the picture that is ready shows the last report.
        return tag, lambda: self._cached(f"{tag}|{at}", lambda: render.render_frame(scene, s.style, fmt, panel))

    def photo(self, headers):
        """The photo for the frame if it is a photo time: (body, type, headers), or None for the trains."""
        s = self.store.get()
        if not s.photo_url or not photos.photo_time(s.photo_times, self.clock()):
            return None
        # The token of this app must not go to the photo server.
        send = {k: v for k, v in headers.items()
                if k.lower() != "authorization" or not (s.require_token or self.access.matches(v))}
        return photos.fetch(s.photo_url, send, s.photo_token)

    def screen(self, width, height, at=None):
        s = self.store.get()
        if at is None:
            self._asked[("screen", width, height)] = self.clock()
        at = at or picture_time(s, self.clock())
        scene = self.scene(s, at=at)
        tag = render.etag(scene, s.style, f"{width}x{height}")
        return tag, lambda: self._cached(f"{tag}|{at}", lambda: render.render_screen(scene, s.style, width, height))

    def prepare(self) -> bool:
        """Make the pictures of the coming refresh if it is time. True if it made them."""
        s, now = self.store.get(), self.clock()
        at = to_prepare(s, now)
        if at is None or self._ready == (at, s):
            return False
        for kind, *what in [k for k, t in list(self._asked.items()) if k[0] == "frame" or now - t < REMEMBER]:
            if kind == "frame":
                self.frame(what[0], panel=what[1], battery=self.frame_status.get("battery"), at=at)[1]()
            else:
                self.screen(*what, at=at)[1]()
        self._ready = (at, s)
        return True

    def keep_ready(self, stop: threading.Event) -> None:
        """Run in a thread: prepare each picture before its refresh."""
        while not stop.wait(5):
            try:
                if self.prepare():
                    print(f"the picture for {self._ready[0]:%H:%M} is ready", flush=True)
            except Exception as e:      # the frame can still ask for a picture
                print(f"prepare: {type(e).__name__}", flush=True)
                stop.wait(30)

    def preview(self, settings, kind: str, art: str | None) -> bytes:
        """kind: "frame" (as the last frame that asked), the name of a panel, the size of a screen, "a4" or "a4pdf"."""
        panel = panels.PANELS.get(kind) or (self.panel if kind == "frame" else None)
        scene = self.scene(settings, 80 if panel else None, art, keep=False)

        def make():
            if kind in ("a4", "a4pdf"):
                return render.render_a4(scene, settings.style, kind == "a4pdf")
            if panel:
                return render.render_frame(scene, settings.style, "looks", panel)
            w, h = (int(n) for n in kind.split("x"))
            return render.render_screen(scene, settings.style, w, h)
        tag = render.etag(scene, settings.style, f"preview-{panel.name if panel else kind}")
        # Not kept: previews must not push out the pictures that are ready for the frames.
        return self._cached(f"{tag}|{getattr(scene, 'updated', '')}", make, keep=False)

    # ---- frame --------------------------------------------------------------
    def saw_frame(self, headers, panel: panels.Panel | None = None) -> int | None:
        """Keep the last report of the frame. `panel`: None if it is not known. Returns the battery level, or None."""
        try:
            battery = int(headers.get("X-Battery-Percentage", ""))
            battery = battery if 0 <= battery <= 100 else None
        except ValueError:
            battery = None
        if headers.get("X-Firmware-Version") or battery is not None:
            self.panel = panel or panels.DEFAULT
            self.frame_status = {
                "seen": self.clock().strftime("%Y-%m-%d %H:%M"), "battery": battery,
                "firmware": (headers.get("X-Firmware-Version") or "")[:40],
                "token": self.access.matches(headers.get("Authorization")),
                "advice": self._advice(headers, panel),
                "panel": panel.name if panel else None,
                "size": f"{headers.get('X-Display-Width', '?')[:5]}x{headers.get('X-Display-Height', '?')[:5]}",
            }
        return battery

    def _advice(self, headers, panel) -> list[str]:
        """What a person must correct on the frame, from the headers of its request."""
        s, now, out = self.store.get(), self.clock(), []
        if headers.get("X-Display-Width") and not panel:
            out.append("The app does not know this panel, so the frame gets a picture for a different panel "
                       "(1200 x 1600, six colours). Look for a newer version of Train Frame.")
        photo = s.photo_url and photos.photo_time(s.photo_times, now)
        if headers.get("X-Rotation-Trigger") == "schedule" and not photo and off_schedule(s, now):
            out.append(f"The frame asked for a picture at {now:%H:%M}, but there is no new picture at that time. "
                       "Compare the schedule rules of the frame with those in “Add a frame”, and make sure that its "
                       "time zone is correct.")
        return out

    def keep_picture(self, address: str, headers, tag: str, body: bytes | None, press: bool = False,
                     panel: panels.Panel = panels.DEFAULT) -> None:
        """Keep what this frame shows now. `body` is the PNG that it got, or None. `press`: as in frame()."""
        if not (headers.get("X-Firmware-Version") or headers.get("X-Battery-Percentage")):
            return      # not a frame: for example a person who opens the picture in a browser

        def picture():
            if body:
                return body
            at = self._moment(press)[1]
            return self.frame("png", self.frame_status.get("battery"), at=at, press=press, panel=panel)[1]()

        try:
            self.frames.saw(address, dict(self.frame_status), tag, picture, panel)
        except Exception as e:      # the frame already has its picture
            print(f"frames: {type(e).__name__}", flush=True)

    def schedule_push(self, headers) -> str | None:
        """New wake times for the frame, sent one time for each change.

        The frame changes X-Config-Last-Updated when it takes them. If a person
        changes the frame later, the server does not change it back.
        """
        from .schedule import config_payload
        s = self.store.get()
        stamp = headers.get("X-Config-Last-Updated")
        if not s.push_schedule or stamp is None:
            return None
        payload = config_payload(s, headers.get("X-Config-Format"), headers.get("X-Rotation-Schedule"))
        if payload is None or (self._pushed.get("payload") == payload and self._pushed.get("stamp") != stamp):
            return None
        self._pushed = {"payload": payload, "stamp": stamp}
        try:
            write_safe(self._push_file, json.dumps(self._pushed))
        except OSError as e:
            print(f"cannot save pushed.json: {type(e).__name__}", flush=True)
        return payload
