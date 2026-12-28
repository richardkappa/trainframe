"""The frames that got a picture from this app, and the picture that each one shows.

A frame does not send its name, so it is known by its address on the home network. A person can give it a
name on the settings page. A change of address makes a new card; the old one can be removed.
"""
from __future__ import annotations

import hashlib
import io
import json
import threading
from datetime import datetime
from pathlib import Path

from PIL import Image

from .files import write_safe
from .panels import DEFAULT, PANELS, Panel

MAX_FRAMES = 12
THUMB = (640, 640)


def frame_id(address: str) -> str:
    return hashlib.sha256(address.encode()).hexdigest()[:12]


class Frames:
    def __init__(self, folder: Path):
        self.folder = folder
        self._file = folder / "frames.json"
        self._lock = threading.Lock()
        try:
            self._items = {str(k): dict(v) for k, v in json.loads(self._file.read_text()).items()}
        except (OSError, ValueError, TypeError, AttributeError):
            self._items = {}

    def _picture(self, key: str) -> Path:
        return self.folder / f"frame-{key}.png"

    @staticmethod
    def _panel(item: dict) -> Panel:
        return PANELS.get(item.get("panel"), DEFAULT)

    def last_panel(self) -> Panel:
        """The panel of the frame that sent the last report."""
        with self._lock:
            return self._panel(max(self._items.values(), key=lambda v: v.get("seen", ""), default={}))

    def _save(self):
        try:
            write_safe(self._file, json.dumps(self._items))
        except OSError as e:
            print(f"cannot save frames.json: {type(e).__name__}", flush=True)

    def saw(self, address: str, report: dict, tag: str, picture, panel=DEFAULT) -> None:
        """Keep the report of a frame. `picture` makes the PNG; it runs only if the picture changed."""
        key = frame_id(address)
        with self._lock:
            item = self._items.get(key, {})
            number = item.get("number") or max([i.get("number", 0) for i in self._items.values()], default=0) + 1
            changed = item.get("tag") != tag or not self._picture(key).exists()
            item.update(report, number=number, address=address)
            self._items[key] = item
            while len(self._items) > MAX_FRAMES:
                self._drop(min((k for k in self._items if k != key), key=lambda k: self._items[k].get("seen", "")))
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

    def list(self) -> list[dict]:
        with self._lock:
            return [{"id": k, "name": v.get("name") or f"Frame {v.get('number', '')}".strip(),
                     **{f: v.get(f) for f in ("address", "seen", "battery", "firmware", "size", "shown", "token", "advice")},
                     "panel": self._panel(v).label if v.get("panel") else None, "shape": self._panel(v).view}
                    for k, v in sorted(self._items.items(), key=lambda kv: kv[1].get("number", 0))]

    def picture(self, key: str) -> bytes | None:
        with self._lock:
            if key not in self._items:          # only known names become a file path
                return None
            try:
                return self._picture(key).read_bytes()
            except OSError:
                return None

    def rename(self, key: str, name: str) -> bool:
        with self._lock:
            if key not in self._items:
                return False
            self._items[key]["name"] = " ".join(str(name).split())[:40]
            self._save()
            return True

    def _drop(self, key: str):
        self._items.pop(key, None)
        try:
            self._picture(key).unlink(missing_ok=True)
        except OSError:
            pass

    def remove(self, key: str) -> bool:
        with self._lock:
            if key not in self._items:
                return False
            self._drop(key)
            self._save()
            return True
