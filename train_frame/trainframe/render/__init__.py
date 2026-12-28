"""Draw a picture. Styles are swappable: add a module to STYLES."""
from __future__ import annotations

import hashlib

from . import art, palette, raster
from .art import drawings, key_for
from .night import Night, build_night
from .scene import Scene, build_scene, refresh_slot
from .styles import orange_side

STYLES = {"orange_side": orange_side}
DEFAULT_STYLE = "orange_side"
VERSION = 27           # add 1 when a drawing or a layout changes, so frames get the new picture

FRAME_SIZE = (1200, 1600)
# picture size -> size of the drawing area (the larger pictures use the same layout)
SCREENS = {
    (1920, 1080): (1920, 1080), (1080, 1920): (1080, 1920),
    (2560, 1440): (1920, 1080), (1440, 2560): (1080, 1920),
}

__all__ = ["art", "STYLES", "SCREENS", "FRAME_SIZE", "Scene", "build_scene", "render_screen", "render_frame", "etag"]


def get_style(name: str):
    return STYLES.get(name, STYLES[DEFAULT_STYLE])


def render_screen(scene: Scene, style: str, width: int, height: int) -> bytes:
    """Full-colour PNG for a computer screen."""
    lw, lh = SCREENS.get((width, height), (width, height))
    return raster.svg_to_png(get_style(style).svg(scene, lw, lh), width, height)


def render_frame(scene: Scene, style: str, fmt: str = "png") -> bytes:
    """Picture for the panel. fmt: "png", "epdgz", or "looks" (a preview with real-looking inks)."""
    st = get_style(style)
    idx = raster.six_colour(st.svg(scene, *FRAME_SIZE), *FRAME_SIZE, st.INKS)
    if fmt == "epdgz":
        return raster.to_epdgz(idx)
    return raster.to_png(idx, palette.LOOKS if fmt == "looks" else palette.PANEL)


def etag(scene: Scene, style: str, kind: str) -> str:
    key = f"{VERSION}|{style}|{kind}|{scene.fingerprint()}"
    return '"' + hashlib.sha256(key.encode()).hexdigest()[:24] + '"'
