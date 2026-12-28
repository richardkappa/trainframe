"""Shapes of icon.svg, the small toy train for the departure list. make_all.py makes the files.

An icon is 108 x 44 units and 1 unit is 1 panel pixel. Put it at whole pixels. The toys are short and
tall, and the lines are 2 pixels wide, so that they are clear after the six-colour conversion.
To add a train, add one line to TOYS in the drawings.py of your batch. Use ink names from trainart.INKS. Solid inks are cleanest.
"""
from trainart import C, Pen

W, H = 108, 44
Y0, Y1, WT, WB = 2, 33, 11, 21            # roof, floor, top and bottom of the windows

def star(p, cab, low, rear=None, gangway=False, body="WHITE", door="ORANGE", line="ORANGE", win="INK", nose="YELLOW"):
    """Upright cab (375, 376, 377, 378). rear: colour behind the curve, for a two-colour side."""
    d = f"M87,{Y0} H35 Q25.7,{Y0} 25.1,8.8 L22,26.8 L24.5,{Y1} H87Z"
    if gangway: p.rect(19, 8.2, 27, 30, "INK", 1)
    p.clip(d); p.rect(20, Y0, 107, Y1, body)
    if rear: p.path(f"M22,{Y0} H68.2 Q80.6,17.5 68.2,{Y1} H22Z", cab)
    p.rect(20, 27, 107, Y1, low); p.rect(32, Y0, 107, 7, "WHITE" if body == "WHITE" else body)
    p.rect(42, 7, 107, 9, line); p.rect(20, Y0, 42, Y1, cab)
    if low != cab: p.rect(20, 27, 42, Y1, low)
    if cab != "YELLOW": p.rect(20, 22 if gangway else 21, 30, 28, nose)
    _door(p, 46, door, 7); _window(p, 68, 82, win); p.unclip(); p.path(d, w=2); p.rect(32, WT, 40, WB, win, 1)

def _door(p, x, ink, top, w=16):
    m = x+w/2; p.rect(x, top, x+w, 32, ink, 0, 2)
    p.rect(x+3, WT, m-1, WB, "INK"); p.rect(m+1, WT, x+w-3, WB, "INK"); p.line(m, WB, m, 31, 1.6)

def _window(p, a, b, ink="INK"):
    p.rect(a, WT, b, WB, ink, 1)
    if ink == "INK": p.path(f"M{b-5},{WT+2} h2.5 L{b-6.5},{WB-2} h-2.5Z", "WHITE")

def networker(p):
    d = f"M87,{Y0} H39 Q30.1,{Y0} 28.2,8.2 L22.9,25.6 H22 V{Y1} H87Z"
    p.clip(d); p.rect(20, Y0, 107, Y1, "WHITE"); p.rect(22, 27, 107, Y1, "BLUE")
    p.path(f"M20,{Y0} H33.2 L27.6,{Y1} H20Z", "YELLOW"); p.path("M20,6.3 H31.9 L28.2,20.6 H20Z", "INK"); p.rect(20, 28, 34.4, Y1, "BLUE")
    _door(p, 46, "BLUE", 7); _window(p, 68, 82); p.unclip(); p.path(d, w=2)

def desiro(p):
    d = f"M87,{Y0} H42.5 Q33.2,2.6 29.4,10.7 Q22.6,23.1 22,29.9 L23.9,{Y1} H87Z"
    p.clip(d); p.rect(20, Y0, 107, Y1, "WHITE"); p.rect(22, Y0, 107, 7, "INK"); p.rect(42, 7, 107, 9, "YELLOW")
    p.path(f"M20,{Y0} H44.9 Q35.6,11.3 31.9,21.8 H20Z", "INK"); p.rect(20, 21.8, 30, 25, "YELLOW")
    _door(p, 46, "BLUE", 7); _window(p, 68, 82); p.unclip(); p.path(d, w=2)

def civity(p):
    """Class 195: sloped black and yellow front, dark blue then white."""
    d = f"M87,{Y0} H41 Q33,{Y0} 31,7 L23,23 Q22,25 22,28 L23.5,{Y1} H87Z"
    p.clip(d); p.rect(20, Y0, 107, Y1, "WHITE"); p.path(f"M20,{Y0} H72 Q70,24 50,{Y1} H20Z", "MIDNIGHT"); p.rect(20, Y0, 107, 6, "BAND")
    p.path("M20,0 H38 L29,21 H20Z", "INK"); p.path(f"M20,20 H30 L28,{Y1} H20Z", "YELLOW")
    p.path(f"M37,{WT} H42 V{WB} H33Z", "WHITE"); _door(p, 47, "MIDNIGHT", 6); p.rect(50, WT, 54, WB, "WHITE"); p.rect(56, WT, 60, WB, "WHITE")
    _window(p, 68, 82); p.unclip(); p.path(d, w=2)

def sprinter(p):
    """Class 156: flat black end with a gangway, dark blue then white."""
    d = f"M87,{Y0} H30 Q23,{Y0} 23,9 V{Y1} H87Z"; p.rect(19, 8, 27, 30, "INK", 1)
    p.clip(d); p.rect(20, Y0, 107, Y1, "WHITE"); p.path(f"M20,{Y0} H80 Q72,16 54,{Y1} H20Z", "MIDNIGHT"); p.rect(20, Y0, 107, 7, "WHITE")
    p.rect(20, 7, 28, Y1, "INK"); p.rect(20, 21, 29, Y1, "YELLOW")
    p.rect(32, 7, 43, 32, "WHITE", 0, 2); p.rect(35, WT, 40, WB, "INK"); p.rect(48, WT, 61, WB, "WHITE", 1); _window(p, 68, 82)
    p.unclip(); p.path(d, w=2)

def fast(p, d, screen, body, roof, low, paint, door, rear=None, side="WHITE", line=None):
    """Long pointed nose. paint: list of (path, ink) on the nose. rear: (path, ink) list behind the door."""
    p.clip(d); p.rect(10, Y0, 107, Y1, body)
    for q, ink in rear or []: p.path(q, ink)
    p.rect(40, Y0, 107, 6, roof)
    if line: p.rect(52, 6, 107, 8, line)
    if low: p.rect(10, 26, 107, Y1, low)
    for q, ink in paint: p.path(q, ink)
    p.path(screen, "INK")
    p.path(f"M51,{WT} H56 V{WB} H47Z", side); p.rect(61, 8, 71, 32, door, 0, 2); p.rect(64, WT, 68, WB, "INK" if door == "WHITE" else side)
    p.unclip(); p.path(d, w=2)

def avanti390(p):
    d = f"M97,{Y0} H52 Q42,{Y0} 35,9 L25,19 Q19,24 19,30 L21,{Y1} H97Z"
    fast(p, d, "M54,0 L45,6 L33,20 H18 V0Z", "MIDNIGHT", "BAND", None, [("M10,21 H29 Q32,26 30,34 H10Z", "YELLOW")], "MIDNIGHT",
         [(f"M85,{Y0} H107 V{Y1} H74Z", "WHITE")], line="ORANGE"); _window(p, 81, 93)

def avanti805(p):
    d = f"M97,{Y0} H56 Q44,{Y0} 35,10 L24,20 Q17,25 17,30 L20,{Y1} H97Z"
    fast(p, d, "M52,0 L42,7 L29,21 H16 V0Z", "MIDNIGHT", "BAND", None, [("M58,0 L45,8.5 L30,23 L27,21 L42,5 L50,0Z", "YELLOW")], "MIDNIGHT",
         [(f"M83,{Y0} H107 V{Y1} H75Z", "ORANGE"), (f"M90,{Y0} H107 V{Y1} H81Z", "WHITE")]); _window(p, 84, 94)

def azuma(p):
    """Class 801: black screen, red nose, white side."""
    d = f"M97,{Y0} H56 Q44,{Y0} 35,10 L24,20 Q17,25 17,30 L20,{Y1} H97Z"
    fast(p, d, "M52,0 L42,7 L29,21 H16 V0Z", "WHITE", "BAND", None,
         [(f"M50,0 H100 V9 Q62,8 48,16 Q36,23 34,{Y1} H10 V20Z", "RED"), (f"M10,28 H33 V{Y1+1} H10Z", "WHITE")], "WHITE")
    _window(p, 77, 93)

def e320(p):
    d = f"M97,{Y0} H56 Q46,{Y0} 37,10 L23,22 Q17,26 17,30 L20,{Y1} H97Z"
    fast(p, d, "M52,0 L43,7 L30,20 L20,25 H14 V0Z", "BLUE", "MIDNIGHT", "WHITE", [("M62,0 Q48,8 40,26 H14 L46,0Z", "YELLOW")], "WHITE", line=None)
    p.rect(76, WT, 83, WB, "WHITE", 1); p.rect(86, WT, 93, WB, "WHITE", 1)

def e300(p):
    d = f"M97,{Y0} H60 Q48,{Y0} 38,11 L22,23 Q16,27 16,31 L19,{Y1} H97Z"
    fast(p, d, "M62,0 Q50,4 42,13 L26,24 H12 V0Z", "BLUE", "BLUE", "WHITE", [("M44,12 Q43,20 36,27 H14 L30,18Z", "YELLOW")], "BLUE", line=None)
    p.rect(40, 25, 96, 27, "YELLOW"); p.rect(61, 24, 71, 32, "BLUE", 0, 2); p.rect(62, 20, 70, 26, "BLUE")
    p.rect(76, WT, 93, WB, "WHITE", 1); p.rect(83.5, WT, 85.5, WB, "BLUE")

def tram(p, d, screen):
    """London trams: green front and roof line, white side, blue at the bottom."""
    p.clip(d); p.rect(10, Y0, 107, Y1, "WHITE"); p.rect(10, Y0, 107, 7, "GREEN"); p.path(f"M10,{Y0} H48 Q42,18 48,{Y1} H10Z", "GREEN")
    p.rect(10, 28, 107, Y1, "BLUE"); p.path(screen, "INK")
    _door(p, 52, "WHITE", 7); _window(p, 72, 84); p.unclip(); p.path(d, w=2); p.rect(37, WT, 43, WB, "WHITE", 1)

def cr4000(p): tram(p, f"M89,{Y0} H32 Q25,{Y0} 24,8 L20,26 V{Y1} H89Z", "M10,0 H36 L31,22 H10Z")
def vario(p): tram(p, f"M89,{Y0} H42 Q33,{Y0} 29,9 L20,24 Q18,27 18,30 L20,{Y1} H89Z", "M10,0 H42 Q36,10 30,23 H10Z")

def bus(p):
    """New Routemaster: two decks, and the curved window of the stairs at the rear."""
    d = "M84,38 V6 Q84,1 79,1 H28 Q23,1 22,6 L19,34 V38Z"
    p.clip(d); p.rect(10, 0, 107, 40, "RED"); p.path("M10,5 H79 Q79,14 73,14 H10Z", "INK"); p.path("M10,20 H58 Q66,18 70,13 H78 Q74,30 60,30 H10Z", "INK")
    for a, b in ((31, 41), (44, 54), (57, 67)): p.rect(a, 7, b, 12, "WHITE")
    p.rect(44, 22, 54, 28, "WHITE")
    p.unclip(); p.path(d, w=2); p.rect(29, 19, 38, 37, "RED", 0, 2); p.rect(32, 22, 35, 33, "WHITE")
    p.rect(21, 15.5, 27, 18.5, "YELLOW")
    for q in (46, 72): p.circ(q, 37, 6.2, "INK"); p.circ(q, 37, 2.8, "WHITE")

def pullman(p):
    d = f"M87,{Y0} H31.3 Q22,{Y0} 22,9.4 V{Y1} H87Z"
    p.clip(d); p.rect(20, Y0, 107, Y1, "UMBER"); p.rect(20, Y0, 107, 7, "WHITE"); p.rect(20, 9, 107, 23, "IVORY")
    for m, n in ((27, 38), (43, 54), (59, 70), (74, 83)):
        p.rect(m, WT, n, WB, "INK", 1); q = (m+n)/2; p.path(f"M{q-2.5},{WB-2} l1.2,-5 h2.6 l1.2,5Z", "YELLOW")
    p.unclip(); p.path(d, w=2)

def steam(p):
    p.rect(24, 28, 84, 34, "INK"); p.rect(20, 27, 26, 35, "RED", 1, 2)
    p.rect(29, 12, 64, 29, "GREEN", 4, 2); p.path("M38,13 V28 H33 Q29,28 29,24 V17 Q29,13 33,13Z", "INK"); p.rect(44, 13, 47, 28, "YELLOW")
    p.path("M31,12 L29,3 H42 L40,12Z", "INK", 2); p.path("M49,12 Q49,6 54,6 Q59,6 59,12Z", "YELLOW", 2)
    p.rect(62, 6, 83, 31, "GREEN", 1, 2); p.rect(59, 2, 86, 7, "INK", 2); p.rect(67, 11, 78, 20, "WHITE", 1, 2)
    for x, r in ((33, 6), (50, 8.5), (71, 8.5)): p.circ(x, 43-r, r, "INK"); p.circ(x, 43-r, r-2.4, "RED"); p.circ(x, 43-r, 1.8, "INK")

def under(p, a, b, wheels=(33, 46, 63, 76)):
    p.rect(a+6, 32, b-5, 36, "INK"); p.rect(b, 27, b+5, 32, "INK", 1)
    if a > 20: p.rect(a-5, 27, a+2, 32, "INK", 1)                                  # a pointed nose has no coupler
    for q in wheels: p.circ(q, 37, 6.2, "INK"); p.circ(q, 37, 3.4, "RED")

FAST = (17, 97, (32, 45, 72, 85))
DARK = dict(body="MIDNIGHT", door="SKY", win="WHITE")
TOYS = {                                   # folder: (drawing, left and right end, wheels)
    "class378-overground":   (lambda p: star(p, "YELLOW", "BLUE"), 22, 87),
    "class377-southern":     (lambda p: star(p, "GREEN", "GREEN", True, True, door="YELLOW", line="YELLOW"), 22, 87),
    "class375-southeastern": (lambda p: star(p, "MIDNIGHT", "MIDNIGHT", gangway=True, **DARK), 22, 87),
    "class376-southeastern": (lambda p: star(p, "MIDNIGHT", "MIDNIGHT", **DARK), 22, 87),
    "class465-southeastern": (networker, 22, 87),
    "class700-thameslink":   (desiro, 22, 87),
    "class195-northern":     (civity, 22, 87),
    "class156-northern":     (sprinter, 22, 87),
    "class390-avanti":       (avanti390, *FAST),
    "class805-avanti":       (avanti805, *FAST),
    "lner-class801":         (azuma, *FAST),
    "class374-eurostar":     (e320, *FAST),
    "class373-eurostar":     (e300, *FAST),
    "tram-cr4000":           (cr4000, 25, 89),
    "tram-variobahn":        (vario, 17, 89),
    "bus-routemaster":       (bus,),
    "british-pullman":       (pullman, 22, 87),
    "clan-line":             (steam,),
}

def icon_svg(toy):
    fn, *ends = toy; p = Pen()
    if ends: under(p, *ends)
    fn(p)
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W*4}" height="{H*4}" viewBox="0 0 {W} {H}"><g>{"".join(p.o)}</g></svg>'
