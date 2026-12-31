"""Measure and fit text with the fonts that the drawing uses."""
from __future__ import annotations

from functools import lru_cache
from xml.sax.saxutils import escape as _escape

from PIL import ImageFont

from .raster import FONT_DIR


@lru_cache(maxsize=4)
def _font(bold: bool):
    return ImageFont.truetype(str(FONT_DIR / f"texgyreheros-{'bold' if bold else 'regular'}.otf"), 200)


@lru_cache(maxsize=20000)
def _units(text: str, bold: bool) -> float:
    """The width at the size 200. The same words are measured many times, at different sizes."""
    return _font(bold).getlength(text)


def width(text: str, size: float, bold: bool = True, spacing: float = 0) -> float:
    return _units(text, bold) * size / 200 + spacing * size * len(text)


def fit(text: str, size: float, max_width: float, min_size: float, bold: bool = True,
        spacing: float = 0) -> tuple[str, float]:
    """Make the text smaller to fit; if it is then still too long, cut it."""
    w = width(text, size, bold, spacing)
    if w > max_width:
        size = max(min_size, size * max_width / w)
        if width(text, size, bold, spacing) > max_width + .5:
            while text and width(text + "…", size, bold, spacing) > max_width:
                text = text[:-1].rstrip(" ,&(-·")
            text += "…"
    return text, size


def wrap(text: str, size: float, max_width: float, bold: bool = True) -> list[str]:
    lines = [""]
    for word in text.split():
        longer = f"{lines[-1]} {word}".strip()
        if lines[-1] and width(longer, size, bold) > max_width:
            lines.append(word)
        else:
            lines[-1] = longer
    return lines


def escape(text: str) -> str:
    return _escape("".join(c for c in text if c >= " "))
