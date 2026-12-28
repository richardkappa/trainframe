"""Trams in sections with a low floor, and parts that all trams use. Owner: batch 7-trams-metros.

    from shapes import tram
    def example(): return tram.low_floor(tram.LONG_NOSE, body="SKY", nose=paint, cab=[("s", 300, 372), ("w", 390, 560)])

A tram has short sections with joints. In drawings.py, the cut-out has the first two sections: cut-out x0, x1 = CUT.
1 unit = 1 cm, rail top at y = 384. All the colours are ink names.
"""
import trains as T
from trainart import C, Pen

LONG_NOSE = "H310 C232,42 184,70 146,126 L80,238 Q54,280 54,308 V326 Q56,346 82,346"        # from the roof to the bottom
STEEP_NOSE = "H250 C196,42 160,58 140,96 L80,236 Q56,276 54,304 V326 Q56,346 82,346"
ROOF_Y, LOW_Y, A_END, B_START, B_END = 40, 346, 800, 846, 1420
CUT = (0, 1476)

def curve(p, d, ink, w): p.o.append(f'<path d="{d}" fill="none" stroke="{C[ink]}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')

def wheels(p, *xs, r=33):
    for x in xs: p.circ(x, 384-r, r, "INK"); p.circ(x, 384-r, r-13, "STEEL"); p.circ(x, 384-r, 8, "SHINE")

def pantograph(p, x, y):
    p.rect(x-60, y-14, x+110, y, "STEEL", 3, 6); p.line(x, y-14, x+88, y-32, 7); p.line(x+88, y-32, x+10, y-52, 7); p.line(x-34, y-52, x+54, y-52, 9)

def pod(p, x0, x1, ink="STEEL", y=ROOF_Y, h=22): p.path(f"M{x0},{y} L{x0+14},{y-h} H{x1-14} L{x1},{y}Z", ink, 6)

def leaf(p, x0, x1, frame, y0=64, y1=334, g=(84, 306)):
    """One door leaf: a frame with tall glass."""
    p.rect(x0, y0, x1, y1, frame, 3, 6); p.glass(x0+9, g[0], x1-9, g[1], 5, 4)

def item(p, kind, a, b, door="BAND", win=(90, 224), **k):
    """("w", x0, x1) a window, ("s", x0, x1) a single door, ("d", x0, x1) a double door."""
    if kind == "w": p.glass(a, win[0], b, win[1], 8)
    elif kind == "s": leaf(p, a, b, door, **k)
    else:
        m = (a+b)/2; leaf(p, a, m, door, **k); leaf(p, m, b, door, **k)

def low_floor(nose_line, body, nose, cab, mid=(("w", 866, 1000), ("d", 1040, 1226), ("w", 1266, 1400)), top=None, band="INK", band_y=(80, 234),
              low=None, low_y=300, door="BAND", side=None, roof="STEEL", joint=(60, 326), wheel_x=(420, 590), pods=((420, 760), (900, 1370)),
              housing=None, over=None):
    """nose(p): paint of the front, cut at the edge of the body. cab: the items of the first section, mid: of the second one.
    top: colour above the windows, low: colour below low_y. side(p, x0, x1): more paint on each section.
    housing(p, x0, x1): panels in front of the wheels. over(p): the last parts of the front (lamps, window of the driver)."""
    p = Pen(); p.rail()
    def section(d, x0, x1, items, first=False):
        p.path(d, body, 12); p.clip(d)
        if top: p.rect(x0-20, 20, x1+20, band_y[0], top)
        p.rect(x0-20, band_y[0], x1+20, band_y[1], band)
        if low: p.rect(x0-20, low_y, x1+20, 360, low)
        if side: side(p, x0, x1)
        if first: nose(p)
        p.unclip(); p.path(d, w=9)
        for i in items: item(p, *i, door=door)
    for a, b in pods: pod(p, a, b, roof)
    wheels(p, *wheel_x)
    section(f"M{A_END},{ROOF_Y} {nose_line} H{A_END}Z", 40, A_END, cab, True)
    if housing: housing(p, wheel_x[0]-60, wheel_x[1]+60)
    section(f"M{B_START},{ROOF_Y} H{B_END} V{LOW_Y} H{B_START}Z", B_START, B_END, mid)
    if over: over(p)
    for x in (A_END, B_END): p.bellows(x, 46, *joint)
    if T.FOLLOW:                                                   # the section with the pantograph, and the next one
        x = B_END+46; e = x+460; wheels(p, x+145, x+315); pantograph(p, x+190, ROOF_Y)
        section(f"M{x},{ROOF_Y} H{e} V{LOW_Y} H{x}Z", x, e, (("w", x+20, x+222), ("w", x+238, x+440)))
        if housing: housing(p, x+85, x+375)
        p.bellows(e, 46, *joint); x = e+46
        section(f"M{x},{ROOF_Y} H{x+1500} V{LOW_Y} H{x}Z", x, x+1500, tuple((k, a+x-B_START, b+x-B_START) for k, a, b in mid))
    return "".join(p.o)

# ---- small toy tram, 108 x 44 ------------------------------------------------------
def toy(p, body, front, door, glass="INK", low=None, top=None, ring=None, slope=9, sweep=None, wire=True):
    """front: colour below the windscreen. ring: a line behind the front. sweep: colour behind the front."""
    d = f"M87,6 H{30+slope} Q{27+slope*.6:g},6 {25+slope*.5:g},11 L22,25 V33 H87Z"
    if wire: p.rect(62, 0, 78, 2, "INK"); p.line(66, 5, 74, 1, 2)
    p.clip(d); p.rect(20, 5, 107, 33, body)
    if top: p.rect(20, 5, 107, 10, top)
    p.rect(20, 11, 107, 22, glass)
    if low: p.rect(20, 27, 107, 33, low)
    if sweep: p.path("M20,0 H48 L42,34 H20Z", sweep)
    p.path(f"M20,0 H{33+slope} L30,23 H20Z", glass); p.path("M20,23 H32 L36,34 H20Z", front)
    if ring: p.path(f"M{33+slope},5 h4 L35,25 L30,29 H20 V26 H28 L31,23Z", ring)
    p.path("M31,13 H36 L31,21 H27Z", "WHITE")
    p.rect(46, 9, 62, 32, door, 0, 2); p.rect(49, 12, 53, 27, "WHITE" if door in ("INK", "BAND", "PLUM") else "INK"); p.rect(55, 12, 59, 27, "WHITE" if door in ("INK", "BAND", "PLUM") else "INK")
    p.rect(68, 13, 82, 20, "WHITE", 1); p.unclip(); p.path(d, w=2)
