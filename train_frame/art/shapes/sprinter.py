"""British Rail Sprinter trains with a flat end: Class 150 and Class 153, with the colours as parameters.

    from shapes.sprinter import class150, class153, CUT150, CUT153
    def class150_example(): return class150(body="WHITE", cab="BLUE", door="YELLOW", gangway=True)

Class 150: 19.7 m, two double doors on each side. gangway=True is the 150/2 (it has a door in the front), False is the 150/1.
Class 153: 23.2 m, one car with a cab at each end, one single door near each end. There is no next vehicle.
All the colours are ink names. In drawings.py: cut-out x0, x1 = CUT150 or CUT153.
"""
import trains as T
from trainart import Pen

CUT150, CUT153 = (0, 2020), (0, 2366)
DOORS150 = (560, 1270)                               # left end of each double door, 150 wide

def flat_end(end):
    """Outline of a car with a flat cab at the left and a flat end at the right."""
    return f"M{end},276 V36 Q{end-2},12 {end-28},8 H96 Q66,10 60,40 L52,120 V326 Q52,334 60,334 H150 L166,292 H{end}Z"

def gangway_end(p):
    p.rect(26, 52, 62, 268, "STEEL", 4, 8); p.line(38, 56, 38, 264, 4); p.line(49, 56, 49, 264, 4)

def cab_window(p, x=114):
    p.rect(x, 84, x+54, 176, "GLASS", 5, 6); p.line(x+27, 86, x+27, 174, 4); p.path(f"M{x+6},90 h12 l-6,80 h-6Z", "SHINE")

def single_door(p, x, ink, wd=104, button=True):
    p.rect(x, 62, x+wd, 276, ink, 4, 6); p.glass(x+24, 84, x+wd-24, 178, 6, 6)
    if button: p.button(x+wd+14, 128)

def _front(p, front, skirt="BAND"):
    p.path("M20,44 H92 V130 L84,196 H20Z", "INK"); p.path("M20,196 H84 L92,270 V350 H20Z", front); p.rect(20, 296, 180, 350, skirt)
    p.path("M92,44 V130 L84,196 L92,270 V296", w=4)

def class150(body="WHITE", cab=None, door="YELLOW", front="YELLOW", roof="ROOF", line=None, low=None, band="BAND", gangway=True,
             detail="INK", paint=None):
    """cab: from the front to the first window. line: thin line below the roof. low: band at the bottom of the side.
    paint(p): more shapes, below the windows and doors; they are cut at the edge of the body."""
    end = 1974; B = flat_end(end); p = Pen(); p.rail(); p.path(f"M160,270 H{end} V298 H160Z", "INK")
    p.box(530, 650, 346, "vent"); p.box(666, 900, 356, "louvre"); p.box(916, 1030, 356, "fan"); p.tank(1050, 1110); p.box(1126, 1420, 350, "panels")
    p.bogie(230, 490); p.bogie(1540, 1800); p.coupler()
    if gangway: gangway_end(p)
    p.path(B, body, 12); p.clip(B)
    if low: p.rect(20, 246, end+10, 290, low)
    if cab: p.path("M20,-5 H286 V300 H20Z", cab)
    if paint: paint(p)
    p.rect(20, -5, end+10, 44, roof)
    if line: p.rect(92, 48, end+10, 56, line)
    _front(p, front)
    if not gangway: p.path("M58,64 H76 V150 L70,184 H56Z", "GLASS"); p.path("M66,68 h8 v40 l-10,60 h-6Z", "SHINE")      # wide front window
    p.unclip(); p.circ(74, 236, 9, "WHITE", 5); p.path(B, w=9); p.line(58, 44, end, 44, 5); cab_window(p)
    p.rect(192, 66, 268, 274, cab or body, 3, 4.5); p.glass(208, 86, 252, 174, 4, 6); p.rect(202, 200, 208, 220, detail, 2)
    for a, b, n in ((310, 542, 2), (736, 1250, 4), (1446, 1920, 4)):
        p.rect(a, 90, b, 186, band, 6); w = (b-a-10)/n
        for i in range(n):
            x = a+10+i*w
            if (a, i) == (736, 1): p.display(x, 100, x+w-10, 176)
            else: p.glass(x, 100, x+w-10, 176, 8, slot=118)
    for x in DOORS150: p.doors(x, 150, door, 62, 274, None, (84, 186), 40, 17); p.button(x+158, 126)
    p.line(166, 280, end, 280, 6); p.rect(1000, 58, 1013, 74, "ORANGE", 2, 3)
    for x in (380, 820, 1260, 1660): p.rect(x, 12, x+130, 30, roof, 5, 4)
    p.bellows(end, 46, 34, 276)
    if T.FOLLOW:
        p.path(f"M{end+46},276 V36 Q{end+48},12 {end+74},8 H3000 V276Z", body, 9); p.rect(end+51, 13, 3000, 44, roof)
        if line: p.rect(end+51, 48, 3000, 56, line)
        if low: p.rect(end+51, 246, 3000, 272, low)
        p.rect(end+110, 90, 3000, 186, band, 6)
        for i in range(3): p.glass(end+120+i*150, 100, end+260+i*150, 176, 8, slot=118)
    return "".join(p.o)

def class153(body="WHITE", cab=None, door="YELLOW", front="YELLOW", roof="ROOF", line=None, low=None, band="BAND", detail="INK", paint=None):
    """The cab at the right is smaller than the cab at the left."""
    end = 2366; p = Pen(); p.rail(); p.path(f"M160,270 H{end-160} V298 H160Z", "INK")
    B = f"M96,8 H{end-96} Q{end-66},10 {end-60},40 L{end-52},120 V326 Q{end-52},334 {end-60},334 H{end-150} L{end-166},292 H166 L150,334 H60 Q52,334 52,326 V120 L60,40 Q66,10 96,8Z"
    p.box(660, 780, 346, "vent"); p.box(796, 1040, 356, "louvre"); p.box(1056, 1170, 356, "fan"); p.tank(1190, 1250); p.box(1266, 1480, 350, "panels"); p.box(1496, 1640, 344, "louvre")
    p.bogie(290, 550); p.bogie(end-550, end-290); p.coupler(); gangway_end(p)
    p.rect(end-60, 302, end-24, 332, "STEEL", 3, 6); p.path(f"M{end-62},276 H{end-28} L{end-10},286 V296 L{end-28},306 H{end-62}Z", "STEEL", 7)   # the other end
    p.rect(end-62, 52, end-26, 268, "STEEL", 4, 8); p.line(end-38, 56, end-38, 264, 4); p.line(end-49, 56, end-49, 264, 4)
    p.path(B, body, 12); p.clip(B)
    if low: p.rect(20, 246, end, 290, low)
    if cab: p.path("M20,-5 H330 V300 H20Z", cab); p.path(f"M{end-20},-5 H{end-290} V300 H{end-20}Z", cab)
    if paint: paint(p)
    p.rect(20, -5, end, 44, roof)
    if line: p.rect(92, 48, end-92, 56, line)
    _front(p, front); e = lambda x: end-x
    p.path(f"M{e(20)},44 H{e(92)} V130 L{e(84)},196 H{e(20)}Z", "INK"); p.path(f"M{e(20)},196 H{e(84)} L{e(92)},270 V350 H{e(20)}Z", front); p.rect(e(180), 296, e(20), 350, "BAND")
    p.path(f"M{e(92)},44 V130 L{e(84)},196 L{e(92)},270 V296", w=4); p.unclip()
    p.circ(74, 236, 9, "WHITE", 5); p.circ(e(74), 236, 9, "RED", 5); p.path(B, w=9); p.line(58, 44, e(58), 44, 5)
    cab_window(p); p.rect(e(152), 84, e(112), 176, "GLASS", 5, 6)
    single_door(p, 206, door); single_door(p, e(276), door, button=False); p.button(e(304), 128)
    p.rect(372, 90, 2010, 186, band, 8)
    for i in range(9):
        a = 388+i*180
        if i == 1: p.display(a, 100, a+160, 176)
        else: p.glass(a, 100, a+160, 176, 8, slot=118)
    p.line(166, 280, e(166), 280, 6); p.rect(1180, 58, 1193, 74, "ORANGE", 2, 3)
    for x in (420, 900, 1380, 1860): p.rect(x, 12, x+130, 30, roof, 5, 4)
    return "".join(p.o)
