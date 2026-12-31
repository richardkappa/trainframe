"""SVG to pixels: full colour for screens, and exact six-colour for the frame."""
from __future__ import annotations

import gzip
import io
import os
import re
import subprocess
import tempfile
import threading
from pathlib import Path

import numpy as np
from PIL import Image

from . import palette

FONT_DIR = Path(__file__).parent / "fonts"
BAND = 100              # rows of the panel in one step: less memory, and the same pixels
_conf_lock = threading.Lock()
_conf_path: str | None = None


def font_config() -> str:
    """A font configuration with the fonts in this repository and no others."""
    global _conf_path
    with _conf_lock:
        if _conf_path is None or not os.path.exists(_conf_path):
            d = tempfile.mkdtemp(prefix="trainframe-fonts-")
            _conf_path = os.path.join(d, "fonts.conf")
            Path(_conf_path).write_text(
                '<?xml version="1.0"?><!DOCTYPE fontconfig SYSTEM "fonts.dtd">'
                f"<fontconfig><dir>{FONT_DIR}</dir><cachedir>{d}/cache</cachedir></fontconfig>"
            )
    return _conf_path


def svg_to_png(svg: str, width: int, height: int) -> bytes:
    p = subprocess.run(
        ["rsvg-convert", "-w", str(width), "-h", str(height)],
        input=svg.encode(), capture_output=True, env={**os.environ, "FONTCONFIG_FILE": font_config()}, timeout=60,
    )
    if p.returncode:
        raise RuntimeError("rsvg-convert: " + p.stderr.decode(errors="replace")[:300])
    return p.stdout


def png_to_pdf(png: bytes, dpi: int) -> bytes:
    """One page with the picture at its true size."""
    buf = io.BytesIO()
    Image.open(io.BytesIO(png)).convert("RGB").save(buf, "PDF", resolution=dpi, quality=95)
    return buf.getvalue()


def _ink_bands(svg: str, width: int, height: int, inks: dict, k: int):
    """For each band of the panel: (its first row, the ink of each of the k x k parts of each of its pixels).

    An ink is its number in `inks`. The large picture is only complete in its 8-bit form: the calculations need
    many times more memory, so they see one band of it at a time.
    """
    img = Image.open(io.BytesIO(svg_to_png(svg, width * k, height * k)))
    img.load()
    rgb = np.array([[int(h[i:i + 2], 16) for i in (1, 3, 5)] for h, *_ in inks.values()], np.int32)
    hexes = (rgb[:, 0] << 16) | (rgb[:, 1] << 8) | rgb[:, 2]
    for y in range(0, height, BAND):
        big = np.asarray(img.crop((0, y * k, width * k, min(y + BAND, height) * k)).convert("RGB"))
        code = (big[..., 0].astype(np.uint32) << 16) | (big[..., 1].astype(np.uint32) << 8) | big[..., 2]
        ink = np.full(code.shape, 255, np.uint8)
        for i, h in enumerate(hexes):
            ink[code == h] = i
        stray = ink == 255  # a pixel that is a mix: take the nearest ink
        if stray.any():
            vals, back = np.unique(code[stray], return_inverse=True)
            v = np.stack([(vals >> 16) & 255, (vals >> 8) & 255, vals & 255], 1).astype(np.int32)
            ink[stray] = ((v[:, None] - rgb[None]) ** 2).sum(2).argmin(1).astype(np.uint8)[back]
        yield y, ink


def six_colour(svg: str, width: int, height: int, inks: dict, k: int = 3) -> np.ndarray:
    """Return a height x width array of panel colour indexes (0 to 5).

    Draw k times too large without smoothing, let each panel pixel take the ink
    that covers most of it, then print each ink as its fixed tile.
    """
    out, tiles = np.zeros((height, width), np.uint8), [t for _, t in inks.values()]
    for y, ink in _ink_bands(svg, width, height, inks, k):
        out[y:y + ink.shape[0] // k] = _tiled(ink, tiles, k, y)
    return out


def _tiled(ink: np.ndarray, tiles: list, k: int, y: int) -> np.ndarray:
    """One band of the panel. `y`: its first row, because the tiles continue from one band to the next."""
    height, width = ink.shape[0] // k, ink.shape[1] // k
    best = np.zeros((height, width), np.uint8)
    idx = np.zeros((height, width), np.uint8)
    for i in range(len(tiles)):
        hit = (ink == i).view(np.uint8)
        if not hit.any():
            continue
        n = sum(hit[a::k, b::k] for a in range(k) for b in range(k))
        m = n > best
        best[m] = n[m]
        idx[m] = i

    out = np.zeros((height, width), np.uint8)
    for i, tile in enumerate(tiles):
        t = np.array(tile, np.uint8)
        t = np.roll(t, -(y % t.shape[0]), 0)
        th, tw = t.shape
        tiled = np.tile(t, (height // th + 1, width // tw + 1))[:height, :width]
        m = idx == i
        out[m] = tiled[m]
    return out


def grays(svg: str, width: int, height: int, inks: dict, tones: dict, levels: int, k: int = 3) -> np.ndarray:
    """Return a height x width array of gray levels, 0 (black) to levels - 1 (white).

    tones: name of an ink -> its gray, 0 to 15. With 16 levels, each gray is a level of the panel and edges are smooth.
    With fewer levels, a gray between two of them is a fixed tile, and an edge takes the nearest level.
    """
    if levels == 16:
        grey = {inks[n][0]: f"#{tones[n] * 17:02x}{tones[n] * 17:02x}{tones[n] * 17:02x}" for n in inks}
        svg = re.sub(r"#[0-9a-f]{6}", lambda m: grey.get(m[0], m[0]), svg)
        im = Image.open(io.BytesIO(svg_to_png(svg, width, height))).convert("L")
        return ((np.asarray(im).astype(np.uint16) + 8) // 17).astype(np.uint8)
    step = 15 // (levels - 1)
    tiles = [palette.fifths(tones[n] * 5 // step, levels) for n in inks]
    tone_of = np.array([tones[n] for n in inks], np.uint16)
    done = np.zeros((height, width), np.uint8)
    for y, ink in _ink_bands(svg, width, height, inks, k):
        out, tone = _tiled(ink, tiles, k, y), tone_of[ink]
        first = ink[::k, ::k]
        parts = [(ink[a::k, b::k], tone[a::k, b::k]) for a in range(k) for b in range(k)]
        edge = np.logical_or.reduce([i != first for i, _ in parts])
        mean = sum(t for _, t in parts) / (k * k * step)
        out[edge] = np.floor(mean[edge] + .5).astype(np.uint8)
        done[y:y + out.shape[0]] = out
    return done


def to_png(idx: np.ndarray, colours=palette.PANEL) -> bytes:
    im = Image.frombytes("P", (idx.shape[1], idx.shape[0]), idx.tobytes())
    im.putpalette([c for rgb in colours for c in rgb])
    buf = io.BytesIO()
    im.save(buf, "PNG", compress_level=9)     # a quarter smaller, so the frame uses its Wi-Fi for less time
    return buf.getvalue()


def to_epdgz(idx: np.ndarray, codes=palette.EPD_CODES) -> bytes:
    """Gzipped raw 4-bit pixels, high nibble first: the firmware's own format."""
    c = np.array(codes, np.uint8)[idx]
    return gzip.compress(((c[:, 0::2] << 4) | c[:, 1::2]).tobytes(), 6, mtime=0)
