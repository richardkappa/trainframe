"""CAF Civity diesel train with a door in the front (Class 196 and 197), with the colours as parameters.

    from shapes.civity import civity, CUT
    def class197_example(): return civity(body="WHITE", cab="BLUE", door="YELLOW")

The first car is 24 m long and has two double doors on each side. The doors, windows and boxes are as on the Class 195 in trains.py.
"""
import trains as T
from trainart import Pen

CAB = ("M2396,10 L214,10 C172,11 142,22 126,46 Q112,70 104,112 L74,232 Q62,256 60,280 V322 Q60,334 72,338 L92,344 H176 L206,292 H2396Z")
CUT = (0, 2448)
DOORS = (670, 1608)                                  # left end of each door, 152 wide

def civity(body="WHITE", cab=None, door="MIDNIGHT", front="YELLOW", roof="STEEL", band=None, line=None, low=None, end=None, detail="INK", paint=None):
    """cab: colour to the end of the cab door. band: round the windows, or None. end: colour of the rear end of the car.
    paint(p): more shapes, below the windows and doors; they are cut at the edge of the body."""
    p = Pen(); p.rail(); p.path("M200,276 H2396 V302 H200Z", "INK")
    p.box(660, 800, 346, "vent"); p.box(816, 1100, 352, "panels"); p.box(1116, 1240, 354, "fan"); p.box(1256, 1420, 352, "louvre"); p.box(1436, 1700, 344, "panels")
    p.bogie(300, 530); p.bogie(1890, 2120); p.coupler()
    p.rect(44, 56, 104, 262, "STEEL", 6, 8)                                                                    # gangway in the front
    for x in (58, 72): p.line(x, 60, x, 258, 4)
    p.path(CAB, body, 12); p.clip(CAB)
    if low: p.rect(200, 246, 2410, 296, low)
    if end: p.rect(2290, 0, 2410, 300, end)
    if cab: p.path("M20,-5 H322 V350 H20Z", cab)
    if paint: paint(p)
    if band: p.rect(330, 88, 2280 if end else 2410, 200, band)
    p.rect(180, 0, 2410, 40, roof)
    if line: p.rect(200, 40, 2410, 48, line)
    p.path("M20,0 H196 C168,16 156,34 148,60 L116,190 H20Z", "INK"); p.path("M20,190 H116 L100,300 H20Z", front); p.rect(20, 300, 240, 350, "BAND")
    p.path("M196,8 C168,18 156,34 148,60 L100,300", w=4); p.unclip()
    p.path("M84,206 H108 L100,232 H76Z", "INK", 3); p.circ(93, 218, 7, "WHITE"); p.path(CAB, w=9); p.line(196, 40, 2396, 40, 4)
    p.path("M172,90 Q174,84 182,84 H214 V176 H156 Q150,176 152,168Z", "GLASS", 6); p.path("M186,88 h12 l-20,84 h-12Z", "SHINE")
    p.rect(236, 66, 314, 276, cab or body, 4, 4.5); p.glass(254, 88, 296, 176, 6, 6); p.rect(246, 200, 252, 220, detail, 2)
    for a, b in ((350, 482), (506, 638), (1060, 1192), (1240, 1372), (1424, 1556), (1812, 1942), (1988, 2118)): p.glass(a, 100, b, 188, 18, 0 if band else 6)
    p.glass(2166, 100, 2272, 188, 18, 0 if band else 6); p.display(874, 100, 1010, 188); p.path("M874,100 H1010 V188 H874Z", w=6)
    for x in DOORS:
        p.doors(x, 152, door, 72, 274, None, (94, 196), 38, 18); p.button(x+160, 128)
        for q in (66, 86): p.circ(x+q, 232, 5.5, "YELLOW", 2)
    p.rect(1033, 56, 1046, 72, "ORANGE", 2, 3); p.line(206, 283, 2396, 283, 6)
    for x in (560, 1300, 1900): p.path(f"M{x},4 L{x+10},-8 H{x+230} L{x+240},4Z", "STEEL", 6)
    p.bellows(2396, 50, 30, 284)
    if T.FOLLOW:
        p.path("M2446,10 H3000 V292 H2446Z", body, 9); p.rect(2451, 15, 3000, 40, roof)
        if low: p.rect(2451, 246, 3000, 288, low)
        if end: p.rect(2451, 40, 2560, 288, end)
        if band: p.rect(2580, 88, 3000, 200, band)
        for a in (2600, 2760): p.glass(a, 100, a+140, 188, 18, 0 if band else 6)
    return "".join(p.o)
