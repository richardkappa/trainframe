"""The panels that the esp32-photoframe firmware can have, and what a frame reports about its own.

A frame sends the size of its panel (X-Display-Width and -Height, always as the panel is made), its colours
(X-Display-Type) and how it hangs (X-Display-Orientation): main/utils.c of the firmware. The list of panels is in
its boards/boards.json. Only the sizes in this file are used: a request cannot ask for a picture of another size.
"""
from __future__ import annotations

from dataclasses import dataclass
from urllib.parse import parse_qs

LEVELS = {"gc16": 16, "gc4": 4, "bw": 2}        # grays of a panel that has no colours
COLOURS = {"spectra6": "six colours", "gc16": "16 grays", "gc4": "4 grays", "bw": "black and white"}
# Some panels of different sizes send the same report, so a person selects the model (frame_types.py).
INCHES = {(1200, 1600, "spectra6"): "13.3 or 7.09", (800, 480, "spectra6"): "7.3", (800, 480, "gc4"): "7.5 or 3.97",
          (800, 480, "bw"): "7.5 or 4.26", (1872, 1404, "gc16"): "10.3", (960, 540, "gc16"): "4.7"}


@dataclass(frozen=True)
class Panel:
    width: int                  # as the panel is made: the picture that the frame gets has this size
    height: int
    kind: str                   # X-Display-Type
    tall: bool                  # the frame hangs in portrait

    @property
    def levels(self) -> int:
        """The number of grays, or 0 for a panel with colours."""
        return LEVELS.get(self.kind, 0)

    @property
    def turned(self) -> bool:
        """The frame hangs in the other direction than the panel is made, so its picture is on its side."""
        return self.tall != (self.height > self.width)

    @property
    def view(self) -> tuple[int, int]:
        """Width and height as a person sees them."""
        return (self.height, self.width) if self.turned else (self.width, self.height)

    @property
    def name(self) -> str:
        """For addresses, and to know a picture again."""
        return f"{self.width}x{self.height}-{self.kind}-{'portrait' if self.tall else 'landscape'}"

    @property
    def label(self) -> str:
        """For the settings page."""
        return self.words(INCHES[self.width, self.height, self.kind])

    def words(self, inches: str) -> str:
        return f"{inches}-inch, {COLOURS[self.kind]}, {'portrait' if self.tall else 'landscape'}"


PANELS = {p.name: p for p in (Panel(*size, tall) for size in INCHES for tall in (size[1] > size[0], size[1] <= size[0]))}
DEFAULT = PANELS["1200x1600-spectra6-portrait"]


def reported(headers) -> Panel | None:
    """The panel in the headers of a request. None if they have no size, or one that is not in the list."""
    kinds = {k: (w, h) for w, h, k in INCHES if (str(w), str(h)) == (headers.get("X-Display-Width"), headers.get("X-Display-Height"))}
    kind = headers.get("X-Display-Type")
    if kind is None and kinds:          # firmware before 2.23
        kind = next(iter(kinds))
        if len(kinds) > 1 and '"black_y"' in (headers.get("X-Color-Palette") or ""):
            kind = "bw"                 # one of the gray panels: black and white is correct for all of them
    if kind not in kinds:
        return None
    w, h = kinds[kind]
    hangs = headers.get("X-Display-Orientation")
    return Panel(w, h, kind, hangs == "portrait" if hangs in ("portrait", "landscape") else h > w)


def asked(headers, query: str = "") -> Panel | None:
    """The panel for a request: the report of the frame, or "?panel=<name>" in the address if there is no report."""
    if headers.get("X-Display-Width"):
        return reported(headers)
    return PANELS.get(parse_qs(query).get("panel", [""])[0])
