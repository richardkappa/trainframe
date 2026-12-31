"""Inks of this style: name -> (full colour, six-colour tile). Each hex value is different.

The names and values are the same as in art/trainart.py (a test makes sure of this).
"""
from functools import lru_cache

from ...palette import LOOKS, B, G, K, R, W, Y, solid


def mix(*five):
    """5x5 tile of five colours on a skewed lattice: even dots and no lines."""
    return [[five[(x + 2 * y) % 5] for x in range(5)] for y in range(5)]


INKS = {
    "INK": ("#14161c", solid(K)),
    "BAND": ("#2f3440", solid(K)),
    "GLASS": ("#565d6b", mix(W, K, K, K, K)),
    "STEEL": ("#4a505e", mix(W, K, K, K, K)),
    "SHINE": ("#7b8393", mix(W, K, W, K, K)),
    "ROOF": ("#c2c5cf", mix(K, W, W, W, W)),
    "WHITE": ("#f3f1ea", solid(W)),
    "PALE": ("#dfe1e6", mix(K, W, W, W, W)),
    "YELLOW": ("#ffd02e", solid(Y)),
    "CREAM": ("#ffe47c", mix(W, Y, W, Y, Y)),
    "IVORY": ("#f6e3b0", mix(Y, W, Y, W, W)),
    "ORANGE": ("#ff7733", mix(Y, R, R, R, R)),
    "RED": ("#b9242b", solid(R)),
    "ROSE": ("#d9476e", mix(W, R, R, R, R)),
    "UMBER": ("#5a3322", mix(R, K, R, K, G)),
    "BLUE": ("#2b4db3", solid(B)),
    "NAVY": ("#223b8f", mix(K, B, B, B, B)),
    "MIDNIGHT": ("#23285f", mix(B, K, B, K, K)),
    "PLUM": ("#5c1f55", mix(R, B, K, R, B)),
    "TEAL": ("#134650", mix(B, G, K, B, K)),
    "SKY": ("#5b8ed2", mix(W, B, B, B, B)),
    "PASTEL": ("#8fb8e6", mix(W, B, W, B, B)),
    "GREEN": ("#1f6b3a", solid(G)),
    "LEAF": ("#6cab74", mix(W, G, G, G, G)),
    "FOREST": ("#173d2c", mix(G, K, G, K, K)),
}
# PAPER is the background on a panel with grays. No drawing uses it, so a train is always clear.
GRAY_INKS = INKS | {"PAPER": ("#c4c8d0", None)}
C = {k: v[0] for k, v in GRAY_INKS.items()}

# The gray of each ink, 0 (black) to 15 (white). It follows how light the ink looks.
TONES = {"INK": 0, "BAND": 2, "GLASS": 3, "STEEL": 4, "SHINE": 8, "ROOF": 11, "WHITE": 15, "PALE": 13, "YELLOW": 13, "CREAM": 14,
         "IVORY": 14, "ORANGE": 9, "RED": 6, "ROSE": 8, "UMBER": 3, "BLUE": 4, "NAVY": 3, "MIDNIGHT": 2, "PLUM": 3, "TEAL": 3,
         "SKY": 8, "PASTEL": 11, "GREEN": 5, "LEAF": 9, "FOREST": 2, "PAPER": 12}
# With few grays, small parts must be one level: dots would hide their shape.
TONES4 = TONES | {"BAND": 0, "RED": 5, "GLASS": 0, "STEEL": 5, "SHINE": 10, "ROOF": 10, "PALE": 15, "YELLOW": 15, "CREAM": 15, "IVORY": 15,
                  "NAVY": 0, "PAPER": 10}
TONES2 = TONES | {"BAND": 0, "GLASS": 0, "STEEL": 0, "SHINE": 15, "ROOF": 12, "PALE": 15, "YELLOW": 15, "CREAM": 15, "IVORY": 15,
                  "RED": 6, "UMBER": 3, "NAVY": 0, "MIDNIGHT": 0, "FOREST": 0, "PLUM": 3, "TEAL": 3, "BLUE": 3, "GREEN": 3,
                  "SKY": 9, "ROSE": 9, "LEAF": 9, "PASTEL": 9, "PAPER": 12}
GRAYS = {16: TONES, 4: TONES4, 2: TONES2}

# Background choices: name -> (ink of the background, ink of the text on it).
# "train" takes the colours of the poster of the train that is shown.
BACKGROUNDS = {
    "orange": ("ORANGE", "WHITE"),
    "train": ("ORANGE", "WHITE"),
    "red": ("RED", "WHITE"),
    "blue": ("BLUE", "WHITE"),
    "green": ("GREEN", "WHITE"),
    "yellow": ("YELLOW", "INK"),
    "white": ("WHITE", "INK"),
}


def _light(ink: str) -> float:
    """How much light an ink gives back on the real panel, 0 to 1: the mean of its dots."""
    def part(v):
        return v / 255 / 12.92 if v / 255 <= .04045 else ((v / 255 + .055) / 1.055) ** 2.4
    dots = [LOOKS[c] for row in INKS[ink][1] for c in row]
    return sum(.2126 * part(r) + .7152 * part(g) + .0722 * part(b) for r, g, b in dots) / len(dots)


@lru_cache(maxsize=None)
def contrast(a: str, b: str) -> float:
    """Contrast of two inks on the panel, 1 (none) to 21. Large words need 3 or more."""
    lo, hi = sorted((_light(a), _light(b)))
    return (hi + .05) / (lo + .05)


def readable(back: str, words: str) -> str:
    """The ink for words on `back`: the ink of the drawing, or black or white if that one is not clear.

    Less than 3 is never used. Less than 4.5 stays only if black or white is not at least two times better."""
    have, best = contrast(back, words), max(("INK", "WHITE"), key=lambda i: contrast(back, i))
    return best if have < 3 or have < 4.5 and contrast(back, best) >= 2 * have else words


def mixed(ink: str) -> bool:
    """True if the ink is made of dots. The dots break thin letters, so words on it are bold."""
    return len({c for row in INKS[ink][1] for c in row}) > 1
