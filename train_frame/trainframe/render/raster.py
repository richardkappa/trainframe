"""SVG to pixels: full colour for screens, and exact six-colour for the frame."""
from __future__ import annotations

import gzip
import io
import os
import subprocess
import tempfile
import threading
from pathlib import Path

import numpy as np
from PIL import Image

from . import palette

FONT_DIR = Path(__file__).parent / "fonts"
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


def six_colour(svg: str, width: int, height: int, inks: dict, k: int = 3) -> np.ndarray:
    """Return a height x width array of panel colour indexes (0 to 5).

    Draw k times too large without smoothing, let each panel pixel take the ink
    that covers most of it, then print each ink as its fixed tile.
    """
    img = Image.open(io.BytesIO(svg_to_png(svg, width * k, height * k))).convert("RGB")
    big = np.asarray(img)
    code = (big[..., 0].astype(np.uint32) << 16) | (big[..., 1].astype(np.uint32) << 8) | big[..., 2]
    del big, img
    names = list(inks)
    rgb = np.array([[int(inks[n][0][i:i + 2], 16) for i in (1, 3, 5)] for n in names], np.int32)
    hexes = (rgb[:, 0] << 16) | (rgb[:, 1] << 8) | rgb[:, 2]

    ink = np.full(code.shape, 255, np.uint8)
    for i, h in enumerate(hexes):
        ink[code == h] = i
    stray = ink == 255  # a pixel that is a mix: take the nearest ink
    if stray.any():
        vals, back = np.unique(code[stray], return_inverse=True)
        v = np.stack([(vals >> 16) & 255, (vals >> 8) & 255, vals & 255], 1).astype(np.int32)
        ink[stray] = ((v[:, None] - rgb[None]) ** 2).sum(2).argmin(1).astype(np.uint8)[back]

    best = np.zeros((height, width), np.uint8)
    idx = np.zeros((height, width), np.uint8)
    for i in range(len(names)):
        hit = ink == i
        n = sum(hit[a::k, b::k].astype(np.uint8) for a in range(k) for b in range(k))
        m = n > best
        best[m] = n[m]
        idx[m] = i

    out = np.zeros((height, width), np.uint8)
    for i, name in enumerate(names):
        t = np.array(inks[name][1], np.uint8)
        th, tw = t.shape
        tiled = np.tile(t, (height // th + 1, width // tw + 1))[:height, :width]
        m = idx == i
        out[m] = tiled[m]
    return out


def to_png(idx: np.ndarray, colours=palette.PANEL) -> bytes:
    im = Image.frombytes("P", (idx.shape[1], idx.shape[0]), idx.tobytes())
    im.putpalette([c for rgb in colours for c in rgb])
    buf = io.BytesIO()
    im.save(buf, "PNG", compress_level=9)     # a quarter smaller, so the frame uses its Wi-Fi for less time
    return buf.getvalue()


def to_epdgz(idx: np.ndarray) -> bytes:
    """Gzipped raw 4-bit pixels, high nibble first: the firmware's own format."""
    c = np.array(palette.EPD_CODES, np.uint8)[idx]
    return gzip.compress(((c[:, 0::2] << 4) | c[:, 1::2]).tobytes(), 6, mtime=0)
