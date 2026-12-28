"""Electrostar with a front gangway (Class 377, 379 and 387), with the colours as parameters.

    from shapes.electrostar import electrostar
    def class387_green(): return electrostar(body="GREEN", door="SHINE", strip=None)

The shape and the small parts come from trains.py. All the colours are ink names.
"""
import trains as T
from trainart import Pen

DOORS = (535, 1431)                                  # left end of each door, 154 wide

def electrostar(body="WHITE", door="FOREST", strip="YELLOW", roof="ROOF", line="ORANGE", low=None, skirt=None,
                step=True, detail="INK", paint=None):
    """body: side and cab. strip: colour between the two door windows, or None. low: band at the bottom of the side.
    skirt: panel below the cab. detail: small marks on the cab door. paint(p): more shapes below the windows and
    doors, for example a line or a coloured panel; they are cut at the edge of the body."""
    p = Pen(); p.rail(); T.star_under(p); T._star_gangway(p); p.coupler()
    p.path(T.STAR, body, 12); p.clip(T.STAR)
    p.rect(168, 0, 2060, 68, roof)
    if low: p.rect(168, 247, 2060, 272, low)
    if skirt: p.path("M40,273 H168 V262 H300 V350 H40Z", skirt)
    p.rect(40, 68, 2060, 74, line)
    if paint: paint(p)
    p.path("M40,74 L92,74 Q82,150 74,205 L40,205Z", "INK"); p.path("M40,205 H74 L70,252 H40Z", "YELLOW"); p.unclip()
    p.path(T.STAR, w=9)
    for a, b in ((262, 520), (702, 1402), (1586, 1925)): p.rect(a, 103, b, 191, "BAND")
    T._star_mainline_windows(p)
    p.line(168, 12, 168, 288, 6); p.line(62, 273, 168, 273, 3.5); p.line(250, 271.5, 2046, 271.5, 6)
    p.circ(134, 300, 6.5, "SHINE", 4); p.circ(119, 222, 9.5, body, 3); T.cab_window(p)
    p.path("M171,77 H249 V270 H171", w=4.5); p.glass(184, 94, 232, 188, 2, 6, split=141); p.rect(205, 205, 211, 220, detail, 2)
    for x in (1000, 1300, 1700): p.grille(x, body)
    p.rect(1053, 78, 1066, 94, "ORANGE", 2, 3)
    for x in DOORS:
        p.doors(x, f=door, y0=76, top=None, g=(106, 192), gw=33, inset=17, inner=strip, step=step)
        for q in (62, 92): p.circ(x+q, 150, *((4.5, "INK") if strip else (5.5, "YELLOW", 3)))
    p.roofhatch(roof); p.roofbox(492, f=roof); p.roofbox(1389, f=roof)
    T.star_end(p, body); return "".join(p.o)
