"""Networker Turbo: diesel trains of Class 165 and 166, with the colours as parameters. Owner: batch 2-london.

    from shapes.networker_turbo import CUT, networker_turbo
    def class165_example(): return networker_turbo(body="WHITE", door="BLUE", low="NAVY")

The front is almost the same as that of the Class 465. The car is 23.5 m long. In drawings.py: cut-out x0, x1 = CUT.
"""
import trains as T
from trainart import Pen

CUT = (0, 2420)

def networker_turbo(body="WHITE", door="NAVY", band="BAND", roof="ROOF", low=None, line=None, front="YELLOW", skirt=None,
                    cab_door=None, detail="INK", edge=None, paint=None):
    """front: the end of the train. skirt: below the front. edge: behind the front, on the side. low: band at the bottom. line: thin line below the roof."""
    end = 2364
    d = T.CAB465.replace("M2154", f"M{end}").replace("H2154", f"H{end}")
    p = Pen(); p.rail(); p.path(f"M240,276 H{end} V300 H240Z", "INK")
    p.tank(730, 800); p.box(816, 1010, 352, "louvre"); p.box(1026, 1250, 360, "panels"); p.box(1266, 1376, 356, "fan"); p.box(1392, 1560, 348, "vent"); p.box(1576, 1720, 352, "louvre")
    p.bogie(318, 578); p.bogie(1830, 2090); p.coupler()
    p.path(d, body, 12); p.clip(d); p.rect(120, 0, end+10, 48, roof)
    if low: p.rect(100, 240, end+10, 296, low)
    if paint: paint(p)
    if line: p.rect(130, 48, end+10, 56, line)
    p.path("M30,48 H156 Q144,56 138,84 L114,200 Q108,236 112,254 V322 H30Z", front); p.path("M30,286 H256 V340 H30Z", skirt or low or body)
    if edge: p.path("M30,48 H176 L136,200 V286 H112 V254 Q108,236 114,200 L138,84 Q144,56 156,48Z", edge)
    p.path("M30,74 H121 L97,192 H30Z", "INK"); p.unclip()
    p.path("M156,52 Q144,58 138,84 L114,200 Q108,236 112,254 V286", w=4); p.line(60, 286, 256, 286, 4); p.path(d, w=9)
    p.path("M106,84 h9 l-20,98 h-14Z", "SHINE"); p.path("M80,216 H106 L104,244 H74Z", "INK", 4); p.circ(91, 230, 8, "WHITE")
    p.rect(170, 64, 262, 278, cab_door or body, 0, 4.5); p.glass(188, 86, 244, 196, 12, 6, split=140); p.rect(196, 214, 202, 236, detail, 2)
    for a, b in ((304, 640), (824, 1600), (1784, 2310)): p.rect(a, 92, b, 196, band)
    for i, (a, b) in enumerate(((318, 462), (480, 624), (840, 980), (998, 1138), (1284, 1424), (1442, 1584), (1800, 1944), (1962, 2106), (2124, 2296))):
        p.glass(a, 102, b, 188, 10, slot=124 if i % 2 else None)
    p.display(1156, 102, 1266, 188, 22)
    for x in (654, 1614): p.doors(x, 156, door, 64, 278, None, (90, 198), 42, 19); p.button(x+164, 124)
    p.rect(1220, 64, 1234, 80, "ORANGE", 2, 3); p.line(262, 283, end, 283, 6)
    for x in (420, 1080, 1860): p.path(f"M{x},14 V32 H{x+160} V14", roof, 3.5); p.line(x+12, 23, x+148, 23, 3)
    p.bellows(end, 56, 40, 292)
    if T.FOLLOW:
        x = end+56; p.path(f"M{x},8 H{x+700} V288 H{x}Z", body, 9); p.rect(x+5, 13, x+700, 48, roof)
        if line: p.rect(x+5, 48, x+700, 56, line)
        if low: p.rect(x+5, 240, x+700, 283, low)
        p.rect(x+50, 92, x+700, 196, band)
        for q in (66, 224, 382): p.glass(x+q, 102, x+q+140, 188, 10)
    return "".join(p.o)
