"""Draw a picture. Styles are swappable: add a module to STYLES."""
from __future__ import annotations

import hashlib
from dataclasses import replace

import numpy as np

from ..panels import DEFAULT, Panel
from . import art, palette, raster
from .art import drawings, key_for
from .night import Night, build_night
from .scene import Scene, build_scene, refresh_slot
from .styles import orange_side

STYLES = {"orange_side": orange_side}
DEFAULT_STYLE = "orange_side"
VERSION = 43           # add 1 when a drawing or a layout changes, so frames get the new picture

# width and height of a panel as a person sees them -> size of the drawing area
AREAS = {
    (1200, 1600): (1200, 1600), (1600, 1200): (1600, 1200), (1404, 1872): (1200, 1600), (1872, 1404): (1600, 1200),
    (800, 480): (1200, 720), (480, 800): (750, 1250), (960, 540): (1280, 720), (540, 960): (720, 1280),
}
# picture size -> size of the drawing area (the larger pictures use the same layout)
SCREENS = {
    (1920, 1080): (1920, 1080), (1080, 1920): (1080, 1920),
    (2560, 1440): (1920, 1080), (1440, 2560): (1080, 1920),
}

# A4 paper, upright: the size of the drawing area, and of the picture at 300 dots per inch
A4_AREA, A4_PIXELS, A4_MARGIN = (1200, 1697), (2480, 3508), 70

__all__ = ["art", "STYLES", "SCREENS", "AREAS", "render_a4", "Scene", "build_scene", "render_screen", "render_frame", "etag"]


def get_style(name: str):
    return STYLES.get(name, STYLES[DEFAULT_STYLE])


def render_screen(scene: Scene, style: str, width: int, height: int) -> bytes:
    """Full-colour PNG for a computer screen."""
    lw, lh = SCREENS.get((width, height), (width, height))
    return raster.svg_to_png(get_style(style).svg(scene, lw, lh), width, height)


def render_a4(scene: Scene, style: str, pdf: bool = False, wide: bool = False, small: bool = False) -> bytes:
    """Full-colour picture for A4 paper: a PNG, or a PDF with one A4 page. `small`: a PNG for the page of the app."""
    scene = replace(scene, frame_margin=A4_MARGIN) if hasattr(scene, "frame_margin") else scene
    area, (w, h) = (A4_AREA[::-1], A4_PIXELS[::-1]) if wide else (A4_AREA, A4_PIXELS)
    png = raster.svg_to_png(get_style(style).svg(scene, *area), *((w // 3, h // 3) if small else (w, h)))
    return raster.png_to_pdf(png, 300) if pdf else png


def render_frame(scene: Scene, style: str, fmt: str = "png", panel: Panel = DEFAULT) -> bytes:
    """Picture for the panel. fmt: "png", "epdgz", or "looks" (a preview with real-looking inks, always upright).

    The size is that of the panel as it is made. If the frame hangs in the other direction, the picture is on its
    side: the firmware shows it as it is, without a dither of its own, only in that size.
    """
    return encode(panel_pixels(scene, style, panel), fmt, panel)


def panel_pixels(scene: Scene, style: str, panel: Panel = DEFAULT) -> np.ndarray:
    """The number of the colour or gray of each pixel, upright."""
    st, view, n = get_style(style), panel.view, panel.levels
    svg = st.svg(scene, *AREAS[view], n)
    return raster.grays(svg, *view, st.GRAY_INKS, st.GRAYS[n], n) if n else raster.six_colour(svg, *view, st.INKS)


def encode(idx: np.ndarray, fmt: str = "png", panel: Panel = DEFAULT) -> bytes:
    """The file for the pixels of panel_pixels(). fmt: as in render_frame()."""
    n = panel.levels
    if n:
        codes, colours, looks = palette.gray_codes(n), palette.gray_panel(n), palette.gray_looks(n)
    else:
        codes, colours, looks = palette.EPD_CODES, palette.PANEL, palette.LOOKS
    if fmt == "looks":
        return raster.to_png(idx, looks)
    if panel.turned:                    # as geometry_fill_row() in main/image_processor.c of the firmware
        idx = np.ascontiguousarray(np.rot90(idx, -1))
    return raster.to_epdgz(idx, codes) if fmt == "epdgz" else raster.to_png(idx, colours)


def etag(scene: Scene, style: str, kind: str) -> str:
    key = f"{VERSION}|{style}|{kind}|{scene.fingerprint()}"
    return '"' + hashlib.sha256(key.encode()).hexdigest()[:24] + '"'
