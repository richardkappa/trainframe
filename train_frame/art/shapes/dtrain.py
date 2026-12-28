"""The old District line train with a new life: Class 484 and 230, with the colours as parameters. Owner: batch 2-london.

    from shapes.dtrain import CUT, dtrain
    def class230_example(): return dtrain(body="WHITE", front="GREEN", door="GREEN")

The car is about 18.4 m long. The first District line cars had four single doors on each side. In drawings.py:
cut-out x0, x1 = CUT. Check photos for the doors: some rebuilt trains have fewer doors (doors=...).
"""
import trains as T
from trainart import Pen

CUT = (0, 1950)
DOORS = (392, 780, 1168, 1556)                       # left end of each door, 112 wide

def dtrain(body="WHITE", front="NAVY", door="NAVY", low=None, roof="ROOF", nose="YELLOW", line=None, detail="SHINE",
           diesel=False, doors=DOORS, paint=None):
    """front: the cab. nose: below the front window. low: band at the bottom. diesel: engine boxes below the floor.
    door: one ink, or one for each door."""
    end = 1898; d = f"M{end},22 H176 C120,22 94,34 88,66 L72,196 V322 Q72,336 86,336 H166 L186,296 H{end}Z"
    ink = lambda i: door if isinstance(door, str) else door[i]                                             # one ink, or one for each door
    p = Pen(); p.rail(); p.path(f"M180,280 H{end} V304 H180Z", "INK")
    if diesel: p.box(740, 960, 356, "louvre", 288); p.box(980, 1200, 356, "panels", 288)
    else: p.box(720, 880, 350, "panels", 288); p.box(900, 1010, 344, "vent", 288); p.box(1030, 1220, 350, "louvre", 288)
    p.bogie(310, 530, 43); p.bogie(1400, 1620, 43); p.coupler()
    p.path(d, body, 12); p.clip(d)
    if low: p.rect(20, 244, end+10, 300, low)
    if paint: paint(p)
    p.rect(150, 0, end+10, 58, roof)
    if line: p.rect(150, 58, end+10, 66, line)
    p.path("M20,0 H210 V340 H20Z", front); p.path("M20,64 H124 Q134,64 132,76 L116,192 H20Z", "INK"); p.path("M20,204 H116 V290 H20Z", nose)
    p.path("M20,300 H200 V350 H20Z", "INK"); p.unclip(); p.path("M116,204 V300", w=4); p.path(d, w=9)
    p.path("M100,78 H112 L98,184 H84Z", "GLASS"); p.circ(96, 250, 11, "WHITE", 4); p.line(210, 26, 210, 292, 5); p.line(74, 300, 190, 300, 4)
    p.rect(224, 76, 302, 276, front, 5, 5); p.glass(240, 98, 286, 188, 8, 6); p.rect(232, 206, 238, 228, detail, 2)
    gaps = [(326, doors[0]), *((a+112, b) for a, b in zip(doors, doors[1:])), (doors[-1]+112, end-8)]
    for a, b in gaps[1:]:
        n = max(1, round((b-a)/150)); w = (b-a-56-(n-1)*14)/n
        for i in range(n): x = a+18+i*(w+14); p.glass(x, 100, x+w, 194, 12, 6); p.rect(x+8, 82, x+w-8, 90, "INK", 3)
    for i, x in enumerate(doors):
        p.rect(x, 72, x+112, 286, ink(i), 8, 6); p.glass(x+24, 98, x+88, 200, 16, 6); p.button(x-26, 128); p.rect(x-2, 283, x+114, 289, "YELLOW", 0, 3)
    p.line(186, 292, end, 292, 6); p.line(210, 58, end, 58, 4)
    for x in (560, 1240): p.path(f"M{x},20 L{x+10},8 H{x+190} L{x+200},20Z", roof, 5)
    p.bellows(end, 52, 60, 292)
    if T.FOLLOW:
        x = end+52; p.path(f"M{x},22 H{x+1000} V296 H{x}Z", body, 9); p.rect(x+5, 27, x+1000, 58, roof)
        if low: p.rect(x+5, 244, x+1000, 291, low)
        for q in (230, 618): p.rect(x+q, 72, x+q+112, 286, ink(-1), 8, 6); p.glass(x+q+24, 98, x+q+88, 200, 16, 6)
        for a, b in ((40, 212), (360, 478), (492, 600)): p.glass(x+a, 100, x+b, 194, 12, 6)
    return "".join(p.o)
