"""Bombardier Turbostar without a front gangway (Class 168/2, 170, 171 and 172/0), with the colours as parameters.

    from shapes.turbostar import turbostar
    def class170_example(): return turbostar(body="WHITE", cab="NAVY", door="YELLOW", line="RED")

The car is 23.6 m long and has two doors on each side, about one third and two thirds along the car. All the
colours are ink names. In drawings.py: cut-out x0, x1 = CUT.
"""
import trains as T
from trainart import Pen

CAB = ("M2414,10 L206,10 C172,11 148,20 134,42 C112,82 90,140 74,202 Q62,236 60,262 V318 Q60,336 74,342 L92,348 "
       "H160 L192,292 H262 L276,272 H2414Z")
CUT = (0, 2480)
DOORS = (672, 1772)                                  # left end of each door, 160 wide
BANDS = ((292, 652), (852, 1752), (1952, 2342))      # the dark window bands
WINDOWS = ((306, 462), (482, 638), (870, 1022), (1048, 1200), (1404, 1556), (1582, 1734), (1970, 2136), (2160, 2326))

def turbostar(body="WHITE", cab=None, door="FOREST", strip=None, roof="STEEL", line=None, low=None, skirt=None, front="YELLOW",
              mask="INK", door_glass=(100, 192), door_top=74, step=True, cab_door=None, detail="INK", cab_side="BAND",
              paint=None):
    """body: side. cab: from the front to the end of the cab door. front: below the windscreen. mask: round the windscreen.
    line: thin line below the roof. low: band at the bottom of the side. skirt: panel below the cab.
    strip: colour between the two door windows, or None. detail: small marks on the cab.
    cab_side: the dark panel on the side of the cab, or None.
    paint(p): more shapes, below the windows and doors; they are cut at the edge of the body."""
    cab = cab or body; p = Pen(); p.rail()
    p.path("M262,268 H2414 V292 H262Z", "INK")                     # engine, fuel and cooler below the floor
    p.tank(646, 700); p.box(714, 872, 354, "panels"); p.box(888, 1010, 350, "louvre"); p.box(1022, 1166, 358, "vent")
    p.box(1182, 1370, 340, "panels"); p.box(1386, 1520, 358, "fan"); p.box(1536, 1676, 344, "louvre"); p.box(1690, 1724, 350)
    p.box(1738, 1836, 352, "vent")
    p.bogie(242, 502); p.bogie(2002, 2262); p.coupler()
    p.path(CAB, body, 12); p.clip(CAB)
    p.path("M30,-5 H270 V350 H30Z", cab); p.rect(200, 0, 2430, 60, roof)
    if low: p.rect(270, 244, 2430, 275, low)
    if paint: paint(p)
    if line: p.rect(120, 60, 2430, 66, line)
    p.path("M30,272 H200 V350 H30Z", skirt or cab)
    p.path("M30,54 H128 C108,96 92,142 82,196 H30Z", mask); p.path("M30,196 H82 L72,240 V266 H30Z", front)
    p.path("M128,54 C108,96 92,142 82,196 H60", w=4); p.unclip(); p.path(CAB, w=9)
    p.line(200, 12, 200, 290, 5); p.line(62, 272, 200, 272, 4); p.line(270, 272, 2414, 272, 6)
    p.path("M92,214 H112 Q118,214 117,220 L113,240 Q112,246 106,246 H86Z", "INK", 3); p.circ(101, 230, 7, "WHITE")    # lamp
    p.rect(204, 72, 276, 270, cab_door or cab, 0, 4.5); p.glass(217, 92, 263, 192, 2, 6, split=142)
    for y in (206, 226): p.line(240, y, 240, y+9, 4, detail)
    if cab_side: p.path("M143,94 H188 V166 H146 Q124,166 125,144 Q130,112 143,94Z", cab_side)                                   # cab side
    for a, b in BANDS: p.rect(a, 92, b, 200, "BAND", 3)
    for i, (a, b) in enumerate(WINDOWS): p.glass(a, 102, b, 190, 5, slot=122 if i in (2, 5, 6) else None)
    p.display(1226, 102, 1378, 190, 24)
    p.rect(1296, 74, 1309, 88, "ORANGE", 2, 3)
    for x in DOORS:
        p.doors(x, 160, door, door_top, 270, None, door_glass, 34, 17, inner=strip, step=step)
        for q in (66, 94): p.circ(x+q, 148, *((4.5, "INK") if strip else (5.5, "YELLOW", 3)))
    for x in (640, 1740):                                          # air conditioning
        p.path(f"M{x},22 V8 H{x+58} L{x+72},-6 H{x+152} L{x+166},8 H{x+224} V22Z", roof, 5); p.line(x+20, 15, x+204, 15, 3)
    for x in (340, 980, 1240, 2080): p.line(x, 36, x+150, 36, 3)
    p.line(2342, 12, 2342, 270, 5); p.bellows(2414)
    if T.FOLLOW:
        p.path("M2474,10 H3000 V272 H2474Z", body, 9); p.rect(2479, 14, 3000, 60, roof); p.rect(2540, 92, 3000, 200, "BAND", 3)
        if line: p.rect(2479, 60, 3000, 66, line)
        if low: p.rect(2479, 244, 3000, 268, low)
        for a in (2558, 2732): p.glass(a, 102, a+152, 190, 5)
    return "".join(p.o)
