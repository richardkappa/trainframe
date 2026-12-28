"""Stadler FLIRT for Great Britain (Class 231, 745, 755 and 756), with the colours as parameters. Owner: batch 2-london.

    from shapes.flirt import CUT, flirt
    def class231_example(): return flirt(body="WHITE", door="RED", edge="RED", power=True)

A low floor between the bogies, one wide door in each car, and one bogie below each joint between two cars. The first
car is about 20 m long. power=True: the second vehicle is the short engine car. In drawings.py: cut-out x0, x1 = CUT.
"""
import trains as T
from trainart import C, Pen

END, JOINT = 2030, 2056
CUT = (0, 2246)

def flirt(body="WHITE", door="RED", band="BAND", edge="RED", roof="STEEL", low=None, line=None, front=None, skirt="STEEL",
          mask="INK", nose=None, power=False, power_ink=None, paint=None):
    """band: round the windows, or None. edge: line round the windscreen. front: below the windscreen. nose: the panel at the lower end of the windscreen. low: band at the
    bottom. paint(p): more shapes, below the windows and doors, cut at the edge of the body."""
    d = (f"M{END},8 H330 C250,9 206,26 178,62 L92,196 Q62,240 58,280 V322 Q58,336 74,340 L100,346 H196 L222,294 H690 L722,330 H1720 L1752,294 H{END}Z")
    p = Pen(); p.rail(); p.path(f"M216,284 H720 V306 H216Z M1730,284 H{END} V306 H1730Z", "INK")
    p.bogie(320, 590); p.bogie(JOINT-135, JOINT+135); p.coupler()
    p.path(d, body, 12); p.clip(d)
    if front: p.path("M20,180 H300 V350 H20Z", front)
    if band: p.path(f"M250,80 H{END+10} V206 H196Z", band)
    if low: p.path(f"M20,262 H{END+10} V340 H20Z", low)
    if paint: paint(p)
    p.rect(240, 0, END+10, 42, roof)
    if line: p.rect(240, 42, END+10, 50, line)
    s = "M20,-5 H326 C258,14 226,32 204,64 L122,204 L20,232Z"
    p.o.append(f'<path d="{s}" fill="{C[mask]}" stroke="{C[edge]}" stroke-width="24" stroke-linejoin="round"/>'); p.path(s, mask)
    if nose: p.path("M20,212 L118,186 L112,220 L100,262 H20Z", nose)
    p.path("M20,304 H236 V350 H20Z", skirt); p.unclip()
    p.path("M286,24 C238,36 216,50 200,74 L128,196 H108 L186,70 C204,44 228,30 262,22Z", "SHINE")
    p.path("M92,226 L138,212 L146,224 L122,246 L80,250Z", "INK", 4); p.path("M102,230 L132,221 L116,238 L96,241Z", "WHITE")
    p.line(60, 304, 214, 304, 4); p.path(d, w=9)
    p.path("M270,98 Q274,90 284,90 H330 V182 H236 Q228,182 232,172Z", "GLASS", 6); p.path("M294,94 h15 l-28,84 h-15Z", "SHINE")
    p.rect(372, 64, 448, 284, body, 6, 5); p.glass(388, 90, 432, 176, 6, 6); p.rect(380, 200, 386, 222, "INK", 2)
    for a, b in ((476, 656), (680, 860), (1144, 1324), (1348, 1528), (1552, 1732), (1756, 1936)): p.glass(a, 92, b, 194, 14, 6)
    p.display(680, 92, 860, 194, 26)
    p.rect(900, 60, 1094, 322, door, 10, 6)                                                                # one wide door
    for a in (922, 1008): p.glass(a, 88, a+64, 226, 18, 6)
    p.line(997, 62, 997, 320, 7); p.button(1108, 150); p.rect(896, 319, 1098, 326, "YELLOW", 0, 3)
    p.rect(990, 44, 1003, 58, "ORANGE", 2, 3); p.line(240, 42, END, 42, 4)
    for a, b in ((420, 760), (820, 1240), (1300, 1720)):                                                        # equipment on the roof
        p.path(f"M{a},6 L{a+12},-14 H{b-12} L{b},6Z", roof, 6)
        for x in range(a+40, b-60, 60): p.line(x, -4, x+30, -4, 3)
    p.bellows(END, 52, 36, 290)
    if T.FOLLOW:
        x = END+52
        if power:
            w = 560; p.path(f"M{x},8 H{x+w} V294 H{x}Z", power_ink or body, 9); p.rect(x+5, 13, x+w, 42, roof)
            for q in (80, 330):
                p.rect(x+q, 70, x+q+170, 230, "STEEL", 6, 6)
                for y in range(88, 226, 18): p.line(x+q+14, y, x+q+156, y, 5)
            p.bellows(x+w, 52, 36, 290); p.bogie(x+w+26-135, x+w+26+135); x += w+52
        p.path(f"M{x},8 H{x+1200} V294 H{x}Z", body, 9); p.rect(x+5, 13, x+1200, 42, roof)
        if band: p.rect(x+5, 80, x+1200, 206, band)
        for q in (60, 264): p.glass(x+q, 92, x+q+180, 194, 14, 6)
    return "".join(p.o)
