"""Inks of this style: name -> (full colour, six-colour tile). Each hex value is different.

The names and values are the same as in art/trainart.py (a test makes sure of this).
"""
from ...palette import B, G, K, R, W, Y, solid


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
C = {k: v[0] for k, v in INKS.items()}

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
