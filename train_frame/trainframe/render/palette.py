"""The panel colours. This is the only place that holds their RGB values.

PANEL is what the frame must receive. The esp32-photoframe firmware shows a PNG
without any dither of its own only if the PNG has the native size of the panel
(1200x1600, also if the frame hangs in the other direction), is not interlaced, and each pixel is exactly one of these values
(main/image_processor.c: `palette`, `check_processed_png`). Any other pixel
makes the firmware dither the whole picture again.

A panel with grays is the same, but its values are r = g = b = 17 x a level from 0 to 15: all 16 levels, 4 of them
(0, 5, 10, 15), or 2 (0, 15). The PNG must have a palette or RGB colours: the firmware refuses a PNG of the type "gray".

LOOKS is about how the inks look on the real panel. It is used only for the
preview on the settings page.
"""

NAMES = ("K", "W", "Y", "R", "B", "G")
K, W, Y, R, B, G = range(6)

PANEL = ((0, 0, 0), (255, 255, 255), (255, 255, 0), (255, 0, 0), (0, 0, 255), (0, 255, 0))
LOOKS = ((25, 30, 33), (232, 232, 232), (239, 222, 68), (178, 19, 24), (33, 87, 186), (18, 95, 32))

# 4-bit codes of the EPDGZ format, in the same order (4 is not used).
EPD_CODES = (0, 1, 2, 3, 5, 6)


def gray_codes(levels: int) -> tuple[int, ...]:
    """The 4-bit codes of the grays, dark to light."""
    return tuple(range(0, 16, 15 // (levels - 1)))


def gray_panel(levels: int) -> tuple:
    """As PANEL, for a panel with grays."""
    return tuple((17 * c,) * 3 for c in gray_codes(levels))


def gray_looks(levels: int) -> tuple:
    """As LOOKS, for a panel with grays."""
    return tuple((round(30 + 200 * c / 15),) * 3 for c in gray_codes(levels))


# Small repeating tiles make the colours between the six inks. There is no error
# diffusion, so flat areas stay flat and edges stay sharp.
def solid(a):
    return [[a]]


def quad(a, b):  # 1 pixel in 4 of a
    return [[a, b], [b, b]]


def check(a, b):  # 1 in 2
    return [[a, b], [b, a]]


def third(a, b):  # 1 in 3
    return [[a, b, b], [b, b, a], [b, a, b]]


def fifth(a, b):  # 1 in 5, on a skewed lattice (makes no lines)
    return [[a if (x + 2 * y) % 5 == 0 else b for x in range(5)] for y in range(5)]


def two5(a, b):  # 2 in 5
    return [[a if (x + 2 * y) % 5 in (0, 2) else b for x in range(5)] for y in range(5)]


def fifths(n, levels):  # a gray of n fifths of a level, on the same lattice
    low, part = divmod(n, 5)
    return [[min(low + ((x + 2 * y) % 5 < part), levels - 1) for x in range(5)] for y in range(5)]
