"""Siemens Desiro with a front gangway (Class 350, 444 and 450), with the colours as parameters. Owner: batch 2-london.

    from shapes.desiro_uk import CUT, desiro_uk
    def class350_example(): return desiro_uk(body="WHITE", cab="NAVY", door="GREEN")

Class 350 and 450: cars of 20.3 m with double doors at one third and two thirds. long=True is the Class 444: cars
of 23.6 m with one narrow door near each end. In drawings.py: cut-out x0, x1 = CUT or CUT_LONG.
"""
import trains as T
from trainart import Pen

CUT, CUT_LONG = (0, 2102), (0, 2424)

def desiro_uk(body="WHITE", cab=None, door="NAVY", band="BAND", roof="ROOF", low=None, skirt="STEEL", front="YELLOW",
              cab_door=None, detail="INK", long=False, panto=False, gangway="BAND", gangway_low=None, paint=None):
    """body: side. cab: a sweep of colour behind the front, or None. band: round the windows, or None. low: band at the
    bottom. front: below the windscreen.
    door: one ink, or one for each door. gangway: the door in the front. gangway_low: its lower half. paint(p): more shapes, below the windows and doors, cut at the edge of the body."""
    end = 2366 if long else 2044
    d = (f"M{end},10 H206 C160,11 132,24 120,52 L92,176 Q70,222 66,262 V318 Q66,334 80,338 L100,342 H182 L208,292 H{end}Z")
    ink = lambda i: door if isinstance(door, str) else door[i]                                             # one ink, or one for each door
    p = Pen(); p.rail(); p.path(f"M204,276 H{end} V302 H204Z", "INK")
    a = 730; q = (end-1380)/3 if not long else (end-1460)/3
    p.box(a, a+q-20, 350, "panels"); p.box(a+q, a+2*q-20, 344, "louvre"); p.box(a+2*q, a+3*q, 350, "panels")
    p.bogie(300, 560); p.bogie(end-560, end-300)
    p.rect(58, 54, 96, 256, gangway, 6, 7)
    if gangway_low: p.rect(62, 176, 96, 252, gangway_low, 3)
    p.line(72, 60, 72, 250, 4); p.coupler()                       # gangway in the front
    p.path(d, body, 12); p.clip(d)
    if cab: p.path("M20,0 H600 C590,120 520,230 420,300 H20Z", cab)
    if low: p.rect(20, 246, end+10, 300, low)
    if paint: paint(p)
    p.rect(200, 0, end+10, 46, roof)
    p.path("M20,0 H214 C180,16 160,34 152,62 L122,186 H20Z", "INK"); p.path("M20,186 H122 C130,222 126,262 112,296 H20Z", front)
    p.path("M20,296 H214 V350 H20Z", skirt); p.unclip()
    p.path("M122,186 C130,222 126,262 112,296", w=4); p.line(68, 296, 204, 296, 4)
    p.path("M150,46 C140,60 136,72 132,90 L114,170 H102 L122,84 C126,64 132,52 142,44Z", "SHINE")
    p.path("M84,214 H112 Q118,214 117,220 L112,246 H76Z", "INK", 3); p.circ(98, 230, 8, "WHITE"); p.path(d, w=9)
    p.path("M182,92 Q184,84 194,84 H214 V176 H168 Q160,176 162,166Z", "GLASS", 5)
    p.rect(232, 66, 306, 272, cab_door or cab or body, 4, 4.5); p.glass(248, 90, 290, 178, 4, 6)
    p.rect(240, 200, 246, 220, detail, 2)
    if band: p.rect(330, 86, end-26, 198, band, 4)
    if long:
        doors, wins = ((420, 98), (2090, 98)), [548+i*186 for i in range(8)]
        for x in wins: p.glass(x, 96, x+160, 188, 12, 6)
        p.glass(2214, 96, 2318, 188, 12, 6)
        for i, (x, w) in enumerate(doors):
            p.rect(x, 62, x+w, 276, ink(i), 6, 6); p.glass(x+24, 86, x+w-24, 192, 10, 6); p.button(x+w+7, 126); p.rect(x-2, 273, x+w+2, 279, "YELLOW", 0, 3)
    else:
        for x, y in ((342, 440), (458, 586), (826, 974), (994, 1142), (1162, 1290), (1512, 1660), (1680, 1828), (1848, 1980)): p.glass(x, 96, y, 188, 12, 6)
        for i, x in enumerate((610, 1320)): p.doors(x, 152, ink(i), 66, 276, None, (90, 194), 42, 17); p.button(x+160, 126)
    p.rect(1120, 58, 1133, 74, "ORANGE", 2, 3); p.line(208, 283, end, 283, 6); p.line(206, 46, end, 46, 4)
    for x in (470, end-760): p.path(f"M{x},8 L{x+12},-6 H{x+300} L{x+312},8Z", roof, 6)
    if panto: T._panto(p, end-260)
    p.bellows(end, 58, 40, 288)
    if T.FOLLOW:
        x = end+58; p.path(f"M{x},10 H{x+900} V292 H{x}Z", body, 9); p.rect(x+5, 15, x+900, 46, roof)
        if low: p.rect(x+5, 246, x+900, 287, low)
        if band: p.rect(x+40, 86, x+900, 198, band)
        for i in range(3): p.glass(x+60+i*186, 96, x+220+i*186, 188, 12, 6)
    return "".join(p.o)
