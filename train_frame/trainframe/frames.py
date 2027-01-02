"""The list of frames: what each one is, its last report, and the picture that it shows.

A person adds a frame on the page and gives it a name. The frame is then known by the id in its picture address,
not by its address on the home network. The main frame is always there: it has the old addresses (/frame.png and
/screen/...) and the settings in settings.json. Each other frame has its settings in settings-<id>.json.
"""
from __future__ import annotations

import io
import json
import os
import re
import secrets
import threading
from datetime import datetime
from pathlib import Path

from PIL import Image

from .files import write_safe
from .frame_types import KINDS, MODELS, SCREENS
from .panels import DEFAULT, PANELS, Panel
from .settings import SettingsError

MAX_FRAMES = 12
THUMB = (640, 640)
FRAME_ID = r"[a-z0-9]{8,12}"
_LETTERS = "abcdefghjkmnpqrstuvwxyz23456789"        # without those that look the same
FIRST = {"name": "My frame", "number": 1, "kind": "eink"}
REPORT = ("address", "seen", "battery", "firmware", "size", "shown", "token", "advice", "several")


class Frames:
    def __init__(self, folder: Path):
        self.folder = folder
        self._file = folder / "frames.json"
        self._lock = threading.Lock()
        self.migrated: list[str] = []       # frames of version 0.31 that need a copy of the settings
        self.main, self._items = self._load()

    # ---- the file -----------------------------------------------------------
    def _load(self) -> tuple[str, dict[str, dict]]:
        try:
            raw = json.loads(self._file.read_text())
            if "version" not in raw:
                return self._migrate({str(k): dict(v) for k, v in raw.items() if re.fullmatch(FRAME_ID, str(k))})
            items = {str(k): dict(v) for k, v in raw["frames"].items()
                     if re.fullmatch(FRAME_ID, str(k)) and v.get("kind") in KINDS}
            for v in items.values():
                v["name"] = str(v.get("name") or "Frame")
            if items[raw["main"]]["kind"] == "eink":
                return raw["main"], items
        except FileNotFoundError:
            pass
        except (OSError, ValueError, TypeError, AttributeError, KeyError) as e:
            print(f"frames.json is not valid ({type(e).__name__})", flush=True)
        try:
            os.replace(self._file, self._file.with_suffix(".bad"))
        except OSError:
            pass
        # The settings of the frames are in their own files, so the frames can come back; only their names are lost.
        found = sorted(m[1] for p in self.folder.glob("settings-*.json") if (m := re.fullmatch(rf"settings-({FRAME_ID})\.json", p.name)))
        items = {key: {**FIRST, "name": f"Frame {n}", "number": n} for n, key in enumerate(found[:MAX_FRAMES - 1], 2)}
        main = self._new_id(items)
        return main, {main: dict(FIRST), **items}

    def _migrate(self, old: dict[str, dict]) -> tuple[str, dict[str, dict]]:
        """The list of version 0.31: each frame was known by its address on the home network.

        The last frame that asked becomes the main one. The others get their own settings (a copy), but can continue
        to use the old address. The ids do not change, so a second try gives the same result.
        """
        if not old:
            main = self._new_id({})
            return main, {main: dict(FIRST)}
        main = max(old, key=lambda k: str(old[k].get("seen", "")))
        for key, item in old.items():
            item.update(name=item.get("name") or f"Frame {item.get('number', '')}".strip(), kind="eink", old=key != main)
        self.migrated = [k for k in old if k != main]
        return main, old

    def save(self) -> None:
        with self._lock:
            self._save()

    def _save(self):
        try:
            write_safe(self._file, json.dumps({"version": 2, "main": self.main, "frames": self._items}))
        except OSError as e:
            print(f"cannot save frames.json: {type(e).__name__}", flush=True)

    @staticmethod
    def _new_id(have) -> str:
        while (key := "".join(secrets.choice(_LETTERS) for _ in range(8))) in have:
            pass
        return key

    def _picture(self, key: str) -> Path:
        return self.folder / f"frame-{key}.png"

    # ---- one frame. The name "" is the main frame ----------------------------
    def ids(self) -> list[str]:
        """The frames that are not the main one."""
        with self._lock:
            return [k for k in self._items if k != self.main]

    def find(self, key: str) -> str | None:
        """"" for the main frame, the id of a different frame, or None."""
        with self._lock:
            return None if key not in self._items else "" if key == self.main else key

    def by_address(self, address: str) -> str:
        """The frame that uses /frame.png from this home address: one of version 0.31, or else the main frame."""
        with self._lock:
            return next((k for k, v in self._items.items() if v.get("old") and v.get("address") == address), "")

    def get(self, who: str = "") -> dict:
        with self._lock:
            return dict(self._items.get(who or self.main, {}))

    @staticmethod
    def _chosen(item: dict) -> Panel | None:
        m = MODELS.get(item.get("model"))
        return m.on(item.get("tall", m.tall)) if m else None

    def chosen(self, who: str = "") -> Panel:
        """The panel that the person selected. The report of a frame goes before it."""
        item = self.get(who)
        return self._chosen(item) or self._usual(item)

    @staticmethod
    def _usual(item: dict) -> Panel:
        """For a model that is not known."""
        return PANELS["1200x1600-spectra6-landscape"] if item.get("tall") is False else DEFAULT

    def panel(self, who: str = "") -> Panel:
        """The panel of the last report, or the selected one."""
        item = self.get(who)
        return PANELS.get(item.get("panel")) or self._chosen(item) or self._usual(item)

    def screen(self, who: str) -> tuple[int, int]:
        item = self.get(who)
        w, h = SCREENS.get(item.get("model"), SCREENS["1920x1080"])
        return (h, w) if item.get("tall") else (w, h)

    # ---- changes --------------------------------------------------------------
    @staticmethod
    def _checked(kind: str, data: dict) -> dict:
        """The type and the direction in a request. SettingsError if they are not valid."""
        model, tall = data.get("model") or "", data.get("tall")
        allowed = {"eink": {"", *MODELS}, "screen": set(SCREENS), "a4": {""}}.get(kind)
        if allowed is None or not isinstance(model, str) or model not in allowed or not isinstance(tall, bool):
            raise SettingsError("This type of frame is not in the list")
        return {"model": model, "tall": tall}

    @staticmethod
    def _name(name, usual: str) -> str:
        return "".join(c for c in " ".join(str(name or "").split()) if c.isprintable())[:40] or usual

    def add(self, data: dict) -> str:
        kind = data.get("kind")
        what = self._checked(kind, data)
        with self._lock:
            if len(self._items) >= MAX_FRAMES:
                raise SettingsError(f"The maximum is {MAX_FRAMES} frames. Remove one first")
            key = self._new_id(self._items)
            number = max([i.get("number", 0) for i in self._items.values()], default=0) + 1
            usual = {"a4": "A4 print", "screen": "Computer"}.get(kind, f"Frame {number}")
            self._items[key] = {"name": self._name(data.get("name"), usual), "number": number, "kind": kind, **what}
            for k in ("several", "before"):         # the person makes the correction now
                self._items[self.main].pop(k, None)
            self._save()
            return key

    def change(self, key: str, data: dict) -> bool:
        with self._lock:
            item = self._items.get(key)
            if not item:
                return False
            new = {}
            if "name" in data:
                new["name"] = self._name(data["name"], item["name"])
            if data.get("use_report") and (panel := PANELS.get(item.get("panel"))):
                same = (m := MODELS.get(item.get("model"))) and m.panel == (panel.width, panel.height, panel.kind)
                new.update(model=item["model"] if same else "", tall=panel.tall)
            elif "tall" in data:
                new.update(self._checked(item["kind"], data))
            item.update(new)
            self._save()
            return True

    def remove(self, key: str) -> bool:
        """The main frame stays, without its report: the old addresses need it. With a different frame in the list,
        it does not show. It comes back if something asks for its picture, or if it is the only frame."""
        with self._lock:
            if key not in self._items:
                return False
            if key == self.main:
                self._items[key] = {**FIRST, "hidden": True} if len(self._items) > 1 else dict(FIRST)
            else:
                del self._items[key]
                if len(self._items) == 1:
                    self._items[self.main].pop("hidden", None)
            self._save()
        try:
            self._picture(key).unlink(missing_ok=True)
        except OSError:
            pass
        return True

    # ---- reports --------------------------------------------------------------
    def touch(self, who: str, seen: str) -> None:
        """A computer got its picture."""
        with self._lock:
            item = self._items.get(who)
            if item and item.get("seen") != seen:
                item.pop("hidden", None)
                item["seen"] = seen
                self._save()

    def saw(self, who: str, address: str, report: dict, tag: str, picture, panel=DEFAULT, old: bool = False) -> None:
        """Keep the report of a frame. `picture` makes the PNG; it runs only if the picture changed.

        `old`: the frame used an address that is not its own.
        """
        with self._lock:
            key = who or self.main
            item = self._items.get(key)
            if item is None:
                return
            changed = item.get("tag") != tag or not self._picture(key).exists()
            last = item.get("address")
            if key == self.main and last and last != address:
                # An address that comes back: two frames use this picture address in turn.
                before = item.get("before", [])
                if address in before:
                    item["several"] = True
                item["before"] = [*[a for a in before if a != last], last][-4:]
            item.pop("hidden", None)
            item.update(report, address=address, old=old and key != self.main)
            self._save()
        if not changed:
            return
        image = Image.open(io.BytesIO(picture())).convert("RGB")
        if panel.turned and image.size == (panel.width, panel.height):
            image = image.transpose(Image.Transpose.ROTATE_90)      # the frame got it on its side
        image.thumbnail(THUMB, Image.LANCZOS)
        small = io.BytesIO()
        image.save(small, "PNG")
        with self._lock:
            if key not in self._items:
                return
            try:
                write_safe(self._picture(key), small.getvalue())
                self._items[key].update(tag=tag, shown=datetime.now().strftime("%H%M%S%f"))
                self._save()
            except OSError as e:
                print(f"cannot save a frame picture: {type(e).__name__}", flush=True)

    # ---- for the page ---------------------------------------------------------
    def _entry(self, key: str, v: dict) -> dict:
        kind, model, main = v["kind"], MODELS.get(v.get("model")), key == self.main
        report, chosen = PANELS.get(v.get("panel")), self._chosen(v)
        tall = v.get("tall")
        differs = None
        if kind == "eink":
            panel = report or chosen
            # The inches are only known from the model, and only if the report agrees with it.
            fits = model and (not report or model.panel == (report.width, report.height, report.kind))
            label = panel.words(model.inches) if fits else panel.label if panel else None
            shape = (panel or self._usual(v)).view
            if panel:
                tall = panel.tall
            if report and chosen and report != chosen:
                differs = f"You selected: {chosen.words(model.inches)}. The frame says: {report.label}."
        else:
            tall = bool(tall)
            way = "portrait" if tall else "landscape"
            if kind == "a4":
                label, shape = f"A4 paper, {way}", (210, 297) if tall else (297, 210)
            else:
                w, h = SCREENS.get(v.get("model"), SCREENS["1920x1080"])
                shape = (h, w) if tall else (w, h)
                label = f"Computer screen, {shape[0]} x {shape[1]}"
        return {"id": key, "name": v["name"], "main": main, "kind": kind, "model": v.get("model") or "",
                "model_name": model.label if kind == "eink" and model else None, "tall": tall, "panel": label, "shape": shape,
                "path": None if kind == "a4" else "/frame.png" if main else f"/frame/{key}.png",
                "old": bool(v.get("old") and v.get("seen")), "hidden": bool(v.get("hidden")), "differs": differs, **{f: v.get(f) for f in REPORT}}

    def list(self) -> list[dict]:
        with self._lock:
            return [self._entry(k, v) for k, v in
                    sorted(self._items.items(), key=lambda kv: (kv[0] != self.main, kv[1].get("number", 0)))]

    def host(self) -> str:
        """The home address of this app that a frame used last, or ""."""
        with self._lock:
            return max(self._items.values(), key=lambda v: str(v.get("seen", "")) if v.get("host") else "", default={}).get("host", "")

    def picture(self, key: str) -> bytes | None:
        with self._lock:
            if key not in self._items:          # only known names become a file path
                return None
            try:
                return self._picture(key).read_bytes()
            except OSError:
                return None
