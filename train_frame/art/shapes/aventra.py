"""Bombardier Aventra for suburban lines, no front gangway (Class 710, 720 and 730), with the colours as parameters.

    from shapes.aventra import aventra
    def class720_example(): return aventra(body="WHITE", band="WHITE", edge="RED", door="RED", skirt="INK")

The first car is about 21.5 m long and has two doors on each side. All the colours are ink names.
In drawings.py: cut-out x0, x1 = CUT. The Class 345 has three doors: it has its own drawing.
"""
import trains as T
from trainart import C, Pen

CAB = ("M2196,10 L246,10 C204,11 176,22 156,46 C122,90 92,152 70,218 L58,254 Q52,268 52,282 V304 Q52,316 66,320 L182,342 "
       "L206,290 H2196Z")
SCREEN = "M20,-5 H252 C212,14 190,32 176,58 C140,104 104,172 78,262 L20,262Z"      # the edge colour is the part next to it
CUT = (0, 2244)
DOORS = (632, 1558)                                  # left end of each door, 170 wide
WINDOWS = ((440, 586), (1024, 1164), (1186, 1326), (1348, 1488), (1776, 1918), (1944, 2086))

def aventra(body="WHITE", band="INK", edge="ORANGE", door="ORANGE", roof="ROOF", line=None, stripe=None, low=None, skirt="BLUE",
            mask="INK", cab=None, cab_door=None, detail="WHITE", band_top=46, panto=False, paint=None):
    """body: side. band: window band, or None. edge: line round the windscreen. line: thin line below the roof.
    stripe: thin line above low. low: band at the bottom of the side. skirt: panel below the cab. cab: side of the cab
    behind the edge. band_top: y of the upper edge of the band (46 is the roof line). cab_door: its colour (the band goes over it if this is None). detail: marks on the cab door.
    paint(p): more shapes, below the windows and doors; they are cut at the edge of the body."""
    p = Pen(); p.rail(); p.path("M206,276 H2196 V304 H206Z", "INK")
    p.box(624, 700, 332); p.box(760, 960, 354, "panels"); p.box(988, 1212, 334, "louvre"); p.box(1236, 1330, 346)
    p.box(1346, 1478, 358, "vent"); p.box(1494, 1618, 350, "panels")
    p.bogie(352, 578); p.bogie(1782, 2006); p.coupler()
    p.path(CAB, body, 12); p.clip(CAB)
    if cab: p.path("M20,-5 H330 V300 H20Z", cab)
    if band: p.path(f"M236,{band_top} H2210 V194 H176 Q120,190 108,164 L150,{band_top}Z", band)
    p.rect(150, 0, 2210, 46, roof)
    if line: p.rect(200, 46, 2210, 53, line)
    if stripe: p.rect(40, 246, 2210, 255, stripe)
    if low: p.rect(40, 255, 2210, 292, low)
    if paint: paint(p)
    p.path("M20,262 L206,272 V350 H20Z", skirt)
    p.o.append(f'<path d="{SCREEN}" fill="{C[mask]}" stroke="{C[edge]}" stroke-width="26" stroke-linejoin="round"/>')
    p.path(SCREEN, mask); p.path("M20,226 H89 L78,262 H20Z", edge)
    p.path("M20,262 L74,265 L206,272 V350 H20Z", skirt); p.unclip()
    p.path("M54,264 L206,273", w=4); p.path(CAB, w=9)
    p.path("M98,206 H116 L108,234 H87Z", "INK", 3)                                                      # lamp
    p.path("M178,82 Q184,72 196,72 H222 V146 L160,138 Q150,136 155,126Z", "INK", 4)                              # cab side
    p.path("M190,82 H214 V136 L166,130Z", "GLASS"); p.path("M200,82 h12 l-18,50 h-13Z", "SHINE")
    p.circ(190, 216, 9, body, 4)
    door_ink = cab_door or band or body
    p.rect(240, 60, 314, 272, door_ink, 8, 4.5)
    if not cab_door and band:                                                                                     # band, then body
        p.rect(243, 194, 311, 246, body)
        if stripe: p.rect(243, 246, 311, 255, stripe)
        if low: p.rect(243, 255, 311, 269, low)
    p.rect(240, 60, 314, 272, "none", 8, 4.5)
    p.glass(262, 82, 294, 142, 6, 5); p.rect(252, 160, 258, 180, detail if door_ink in ("INK", "BAND", "MIDNIGHT", "NAVY") else "INK", 2)
    for a, b in WINDOWS: p.glass(a, 88, b, 184, 12, 0 if band in ("INK", "BAND") else 6)
    p.display(862, 88, 1002, 184, 26)
    if band not in ("INK", "BAND"): p.rect(862, 88, 1002, 184, "none", 6, 6)
    p.rect(1176, 64, 1189, 78, "ORANGE", 2, 3)
    for x in DOORS:
        p.rect(x, 58, x+170, 276, door, 0, 6)
        for a in (x+22, x+104): p.glass(a, 80, a+44, 190, 20, 6)
        p.line(x+85, 60, x+85, 274, 7); p.button(x+180, 126)
    p.line(206, 283, 2196, 283, 6); p.line(236, 46, 2196, 46, 4)
    p.path("M390,8 L398,-4 H580 L588,8Z", roof, 5); p.path("M910,8 L920,-6 H1370 L1380,8Z", roof, 5)
    for x in range(940, 1340, 80): p.line(x, 1, x+44, 1, 3)
    if panto: T._panto(p, 1880)
    p.line(2130, 12, 2130, 280, 4); p.bellows(2196, 48, 36, 286)
    if T.FOLLOW:
        p.rect(2244, 10, 3000, 288, body, 0, 9)
        if band: p.rect(2249, band_top, 3000, 194, band)
        p.rect(2249, 14, 3000, 46, roof)
        if stripe: p.rect(2249, 246, 3000, 255, stripe)
        if low: p.rect(2249, 255, 3000, 283, low)
        for a in (2290, 2458): p.glass(a, 88, a+142, 184, 12, 0 if band in ("INK", "BAND") else 6)
        p.rect(2640, 58, 2810, 276, door, 0, 6)
    return "".join(p.o)
