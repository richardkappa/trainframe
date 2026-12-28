"""BREL Class 158 and 159, with the colours as parameters. Owner: batch 2-london.

    from shapes.sprinter158 import CUT, sprinter158
    def class158_example(): return sprinter158(body="WHITE", cab="NAVY", door="GREEN")

The car is about 22.6 m long and has a double door near each end. In drawings.py: cut-out x0, x1 = CUT.
"""
import trains as T
from trainart import Pen

CUT = (0, 2330)

def sprinter158(body="WHITE", cab=None, door="NAVY", band="BAND", roof="ROOF", low=None, line=None, front="YELLOW",
                mask="INK", detail="INK", gangway="STEEL", paint=None):
    """cab: a sweep of colour behind the front, or None. mask: black part of the front. gangway: the door in the front.
    door: one ink, or one for each door. low: band at the bottom.
    line: thin line below the roof. paint(p): more shapes below the windows and doors, cut at the edge of the body."""
    end = 2272; d = f"M{end},12 H190 C150,13 124,24 114,50 L74,212 Q66,232 66,262 V322 Q66,336 80,338 H176 L204,292 H{end}Z"
    ink = lambda i: door if isinstance(door, str) else door[i]                                             # one ink, or one for each door
    p = Pen(); p.rail(); p.path(f"M200,274 H{end} V298 H200Z", "INK")
    p.tank(720, 790); p.box(806, 1000, 352, "louvre"); p.box(1016, 1230, 360, "panels"); p.box(1246, 1356, 356, "fan"); p.box(1372, 1590, 348, "louvre")
    p.bogie(292, 552); p.bogie(1722, 1982)
    p.rect(34, 50, 100, 262, gangway, 4, 8)
    for x in (48, 61): p.line(x, 56, x, 256, 4)
    p.coupler(); p.path(d, body, 12); p.clip(d)
    if cab: p.path("M20,0 H760 C740,130 650,230 520,300 H20Z", cab)
    if low: p.rect(20, 242, end+10, 300, low)
    if paint: paint(p)
    p.rect(180, 0, end+10, 52, roof)
    if line: p.rect(180, 52, end+10, 59, line)
    p.path("M20,0 H200 C168,18 156,34 148,60 L112,204 H20Z", mask); p.path("M20,204 H112 L104,270 V300 H20Z", front); p.path("M20,298 H214 V350 H20Z", "INK")
    p.unclip(); p.path("M148,60 L112,204 L104,270 V298", w=4); p.path(d, w=9)
    p.path("M128,66 H140 L110,190 H98Z", "GLASS"); p.circ(90, 238, 9, "WHITE", 4)
    p.path("M170,90 H226 V172 H150Z", "GLASS", 5); p.path("M196,94 h14 l-22,74 h-14Z", "SHINE"); p.rect(236, 200, 242, 222, detail, 2)
    p.rect(480, 88, 1986, 198, band, 4)
    for i in range(8):
        x = 496+i*186
        p.glass(x, 98, x+166, 188, 6, slot=122 if i in (1, 4, 6) else None)
    p.display(868, 98, 1034, 188, 24)
    for i, x in enumerate((286, 2030)):
        p.doors(x, 158, ink(i), 66, 274, None, (92, 194), 42, 18); p.button(x+168 if x < 900 else x-26, 126)
    p.line(204, 283, end, 283, 6); p.line(180, 52, end, 52, 4); p.rect(1180, 64, 1193, 80, "ORANGE", 2, 3)
    for x in (560, 1300): p.path(f"M{x},10 L{x+12},-3 H{x+240} L{x+252},10Z", roof, 5)
    for x in (900, 1700): p.line(x, 32, x+150, 32, 3)
    p.line(2222, 14, 2222, 280, 4); p.bellows(end, 58, 44, 288)
    if T.FOLLOW:
        x = end+58; p.path(f"M{x},12 H{x+800} V292 H{x}Z", body, 9); p.rect(x+5, 17, x+800, 52, roof)
        if low: p.rect(x+5, 242, x+800, 287, low)
        p.doors(x+84, 158, ink(1), 66, 274, None, (92, 194), 42, 18); p.rect(x+290, 88, x+800, 198, band, 4)
        for i in range(2): p.glass(x+306+i*186, 98, x+472+i*186, 188, 6)
    return "".join(p.o)
