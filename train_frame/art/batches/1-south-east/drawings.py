"""Batch 1: suburban lines of south and east London, Kent and Sussex."""
import trains as T
from icons import FAST, WB, WT, Y0, Y1, _door, _window, fast, star
from shapes.aventra import CUT as AVENTRA_CUT, aventra
from shapes.electrostar import electrostar
from shapes.turbostar import CUT as TURBO_CUT, turbostar
from trainart import Pen

# ---- Class 395 ------------------------------------------------------------------------
CAB395 = ("M2134,20 L470,20 C404,20 346,34 292,62 L160,136 C112,166 70,206 54,248 Q46,272 54,296 L72,322 Q84,344 112,348 "
          "H204 L238,294 H2134Z")
def class395():
    p = Pen(); p.rail(); p.path("M232,276 H2134 V304 H232Z", "INK")
    p.bogie(296, 566); p.bogie(1746, 2016)
    p.path("M650,282 H1672 L1642,352 H680Z", "NAVY", 8)                                        # panels below the floor
    for x in range(780, 1640, 110): p.line(x, 288, x, 348, 4)
    for x in (1236, 1456):
        for q in range(0, 66, 13): p.line(x+q-18, 304, x+q-18, 334, 5)
    p.path(CAB395, "NAVY", 12); p.clip(CAB395)
    p.path("M430,0 H2150 V40 H330Z", "BAND"); p.path("M300,72 Q392,46 470,46 H2150 V54 H470 Q392,54 306,80Z", "ORANGE")
    p.rect(500, 98, 2150, 188, "BAND")
    p.path("M30,280 V214 L150,130 L196,150 C182,190 142,226 96,252 L46,282Z", "YELLOW")
    p.path("M140,140 L296,46 C344,20 400,8 480,10 V40 C420,42 370,52 326,74 L190,152Z", "INK"); p.unclip()
    p.path("M196,150 C182,190 142,226 96,252 L50,280", w=4)
    p.path("M172,136 L296,66 C322,54 344,48 366,44 L322,68 L192,142Z", "GLASS"); p.path("M216,112 L262,86 L240,114 L200,137Z", "SHINE")
    p.path("M100,210 L148,176 L154,186 L112,220 L92,226Z", "INK", 4); p.path("M112,212 L142,190 L112,214Z", "WHITE", 3)
    p.path("M122,262 Q180,240 262,262 M122,262 V306 Q180,322 226,306", w=4); p.rect(98, 276, 112, 304, "YELLOW", 4, 3)
    p.path(CAB395, w=9)
    p.path("M312,130 Q336,92 392,88 V112 Q356,134 312,138Z", "INK", 5); p.path("M332,124 Q350,102 382,98 V108 Q360,124 332,128Z", "GLASS")
    p.rect(424, 68, 484, 266, "NAVY", 5, 5); p.glass(438, 82, 470, 150, 5, 5); p.rect(434, 180, 440, 206, "SHINE", 2)
    for a, b in ((798, 908), (956, 1066), (1114, 1224), (1272, 1382), (1430, 1540), (1810, 1920), (1968, 2030)): p.glass(a, 104, b, 182, 12)
    for x, q in ((624, 762), (1588, 1562)):                                                      # each door is one leaf
        p.rect(x, 70, x+124, 268, "PASTEL", 8, 6); p.glass(x+38, 86, x+86, 184, 18, 6); p.rect(x-3, 265, x+127, 272, "YELLOW", 0, 3)
        p.rect(q, 126, q+15, 160, "INK", 3); p.circ(q+7.5, 143, 5.5, "YELLOW")
    p.rect(1160, 66, 1173, 82, "ORANGE", 2, 3); p.line(238, 285, 2134, 285, 6)
    p.path("M520,18 L534,4 H1560 L1580,18Z", "STEEL", 6)
    for x in range(620, 1540, 100): p.line(x, 6, x, 16, 3)
    p.rect(1690, 6, 2010, 18, "STEEL", 3, 5); p.line(1770, 4, 1880, -14, 7); p.line(1880, -14, 1780, -26, 7); p.line(1740, -26, 1826, -26, 9)
    p.bellows(2134, 44, 36, 288)
    if T.FOLLOW:
        # a middle car: 20 m long, with no pantograph (only the two end cars have one). The app mirrors its first half
        x = 2178; p.path(f"M{x+100},276 H{x+1900} V304 H{x+100}Z", "INK"); p.bogie(x+118, x+388)
        p.path(f"M{x+462},282 H{x+1538} L{x+1508},352 H{x+492}Z", "NAVY", 8)
        for a in range(x+600, x+1450, 100): p.line(a, 288, a, 348, 4)
        p.path(f"M{x},20 H{x+2000} V294 H{x}Z", "NAVY", 9); p.rect(x+5, 24, x+1995, 40, "BAND"); p.rect(x+5, 46, x+1995, 54, "ORANGE"); p.rect(x+5, 98, x+1995, 188, "BAND")
        for a in (104, 214, 594, 740, 886, 1040): p.glass(x+a, 104, x+a+100, 182, 12)
        p.rect(x+422, 70, x+546, 268, "PASTEL", 8, 6); p.glass(x+460, 86, x+508, 184, 18, 6); p.rect(x+419, 265, x+549, 272, "YELLOW", 0, 3)
        p.rect(x+560, 126, x+575, 160, "INK", 3); p.circ(x+567.5, 143, 5.5, "YELLOW"); p.line(x+5, 285, x+1995, 285, 6)
        p.path(f"M{x+560},18 L{x+574},4 H{x+1426} L{x+1440},18Z", "STEEL", 6)
    return "".join(p.o)

# ---- Class 707 and 717: the family of the Class 700 -----------------------------------------
CAB717 = ("M2090,10 L206,10 C172,11 148,22 134,50 C112,96 96,140 86,182 L66,232 Q54,258 52,284 V318 Q52,328 62,332 "
          "L84,342 H156 L190,300 H262 V282 H2090Z")
def desiro_city(outline, body, door, front, roof="BAND", flash=None, line=None, sill="STEEL", cab_door=None, detail="INK"):
    """front(p): the paint of the front, cut at the edge of the body."""
    p = Pen(); p.rail(); p.path("M256,276 H2090 V304 H256Z", "INK")
    def wheels(a, b):                                                                             # frame inside the wheels
        m = (a+b)/2; p.rect(a-10, 296, b+10, 330, "STEEL", 0, 6); p.path(f"M{m-46},284 H{m+46} L{m+36},306 H{m-36}Z", "STEEL", 5)
        for x in (a, b):
            for r, f in ((43, "INK"), (34, "STEEL"), (29, "INK"), (24, "SHINE")): p.circ(x, 341, r, f)
            p.circ(x, 341, 9, "STEEL", 4)
            for dx, dy in ((0, -17), (0, 17), (-17, 0), (17, 0)): p.circ(x+dx, 341+dy, 2.6, "INK")
        p.line(a+54, 346, b-54, 346, 6)
    p.box(560, 640, 350, "vent"); p.box(656, 1010, 336, "panels"); p.box(1026, 1290, 352, "panels"); p.box(1306, 1400, 340, "louvre"); p.box(1416, 1570, 346)
    wheels(236, 456); wheels(1712, 1932); p.coupler()
    p.path(outline, body, 12); p.clip(outline); p.rect(120, 0, 2100, 36, roof)
    if flash:
        p.path("M130,36 H470 L330,284 H262 V350 H40 V200Z", flash); p.path("M1836,284 L1960,36 H2060 L1936,284Z", flash)
    if line: p.rect(150, 40, 2100, 47, line)
    front(p); p.rect(262, 270, 2100, 284, sill); p.unclip(); p.path(outline, w=9)
    p.line(168, 36, 2090, 36, 4); p.line(262, 280, 2090, 280, 6); p.line(56, 296, 190, 296, 3.5)
    p.rect(200, 56, 274, 272, cab_door or body, 0, 4.5); p.glass(218, 98, 252, 172, 3, 6); p.rect(222, 190, 228, 208, detail, 2)
    for a, b in ((364, 512), (858, 1069), (1116, 1328), (1673, 1822), (1865, 2014)): p.glass(a, 98, b, 188, 16, 6)
    p.rect(1086, 64, 1099, 80, "ORANGE", 2, 3)
    for x in (607, 1426):
        p.rect(x, 62, x+152, 274, door, 0, 5); p.line(x+76, 63, x+76, 273, 7)
        for a in (x+16, x+96): p.glass(a, 86, a+40, 190, 16, 6)
        p.button(x+160, 126); p.rect(x-3, 271, x+155, 278, "YELLOW", 0, 3)
    p.path("M850,8 L862,-10 H1310 L1322,8Z", "ROOF", 7)
    for x in range(880, 1300, 60): p.line(x, -1, x+36, -1, 3)
    p.bellows(2090, 40, 30, 284)
    if T.FOLLOW:
        p.path("M2130,10 H2700 V282 H2130Z", body, 9); p.rect(2135, 14, 2700, 36, roof)
        if line: p.rect(2135, 40, 2700, 47, line)
        for a in (2210, 2402): p.glass(a, 98, a+148, 188, 16, 6)
    return "".join(p.o)

def _lamp(p):
    p.path("M70,206 L114,190 L124,198 L110,222 L64,232Z", "INK", 4); p.path("M80,212 L104,203 L100,215 L78,222Z", "WHITE")

def class707():
    def front(p):
        p.path("M110,-4 H208 Q182,30 166,60 L128,150 Q118,172 112,182 H30 V90Z", "INK")
        p.path("M30,180 H113 L150,196 C150,220 132,246 96,258 H30Z", "YELLOW"); p.path("M113,180 L150,196 C150,220 132,246 96,258 H60", w=4)
        p.path("M146,56 Q120,98 104,146 L113,146 Q126,104 148,70Z", "SHINE"); _lamp(p)
    return desiro_city(T.CAB700, "MIDNIGHT", "SKY", front, line=None, sill="INK", detail="SHINE")

def class717():
    def front(p):                                                                                 # flatter, with a door in the front
        p.path("M100,-4 H214 Q178,24 160,58 C138,104 124,142 114,180 L30,192 V60Z", "INK")
        p.o.append('<path d="M214,42 Q180,46 165,74 C143,114 131,148 120,186" fill="none" stroke="#ff7733" stroke-width="7"/>')
        p.path("M140,60 C122,96 110,128 102,164 H113 C122,130 134,98 150,68Z", "SHINE"); _lamp(p)
        p.path("M96,238 V292", w=4)                                                                # edge of the fold-down door
    return desiro_city(CAB717, "PALE", "SKY", front, flash="WHITE", line="ORANGE", cab_door="WHITE")

# ---- Class 171 --------------------------------------------------------------------------
def class171():
    def paint(p):
        p.rect(700, 246, 2400, 275, "PALE")
        p.path("M30,-5 H740 C860,70 896,120 892,166 C886,214 850,250 800,275 H262 V300 H30Z", "LEAF")
        p.path("M2430,66 H2330 C2262,84 2226,136 2226,176 C2226,226 2258,258 2310,275 H2430Z", "LEAF")
        p.rect(200, 0, 2430, 60, "STEEL"); p.rect(280, 67, 668, 80, "YELLOW")
        p.path("M290,92 H168 Q120,98 114,146 Q118,196 166,200 H290Z", "FOREST")
    return turbostar(body="WHITE", cab="LEAF", door="FOREST", strip="YELLOW", line="ORANGE", cab_side=None, paint=paint)

# ---- Class 377, 379 and 387 ------------------------------------------------------------------
def class377():
    def paint(p): p.rect(252, 80, 533, 202, "YELLOW", 0, 4)
    return electrostar(body="MIDNIGHT", door="SKY", strip=None, roof="MIDNIGHT", detail="SHINE", paint=paint)
def class387_southern(): return electrostar(door="NAVY")
def class387_great_northern(): return electrostar(door="FOREST")
def class379():
    return electrostar(door="MIDNIGHT", strip=None, paint=lambda p: p.rect(252, 82, 1360, 92, "YELLOW"))
def class387_gatwick():
    def paint(p):
        for a, b in ((252, 760), (1340, 2060)): p.rect(a, 212, b, 220, "WHITE")
    return electrostar(body="RED", door="ROOF", strip=None, roof="STEEL", paint=paint)

def class710(): return aventra(stripe="ORANGE", low="BLUE")

# ---- small toy trains, 108 x 44 ------------------------------------------------------------------
def toy_395(p):
    d = f"M97,{Y0+1} H56 Q46,{Y0+1} 38,8 L24,19 Q17,25 17,30 L20,{Y1} H97Z"
    fast(p, d, "M56,0 L46,6 L33,16 L26,18 V0Z", "NAVY", "BAND", None, [("M10,16 H30 L36,18 Q32,25 18,30 H10Z", "YELLOW")], "SKY", line="ORANGE")
    _window(p, 77, 93, "WHITE")

def toy_city(p, body, door, nose, win="INK", line=None):
    d = f"M87,{Y0} H42.5 Q33.2,2.6 29.4,10.7 Q22.6,23.1 22,29.9 L23.9,{Y1} H87Z"
    p.clip(d); p.rect(20, Y0, 107, Y1, body); p.rect(22, Y0, 107, 6, "INK")
    if line: p.rect(38, 6, 107, 8, line)
    p.path(f"M20,{Y0} H44.9 Q35.6,11.3 31.9,20 H20Z", "INK"); p.path("M20,20 H33 Q32,26 26,28 H20Z", nose)
    _door(p, 46, door, 7); _window(p, 68, 82, win); p.unclip(); p.path(d, w=2)

def toy_turbo(p):
    d = f"M87,{Y0} H38 Q30,{Y0} 28,8 L22.5,24 L23,{Y1} H87Z"
    p.clip(d); p.rect(20, Y0, 107, Y1, "WHITE"); p.path(f"M20,{Y0} H68 Q80,17 68,{Y1} H20Z", "GREEN"); p.rect(34, Y0, 107, 6, "INK")
    p.path("M20,6 H32 L27,19 H20Z", "INK"); p.path("M20,20 H28 L26,27 H20Z", "YELLOW"); p.rect(34, WT, 41, WB, "WHITE", 1)
    _door(p, 46, "YELLOW", 7); _window(p, 68, 82); p.unclip(); p.path(d, w=2)

def toy_aventra(p):
    d = f"M87,{Y0} H43 Q35,{Y0} 31,9 L22.5,25 L23,{Y1} H87Z"
    p.clip(d); p.rect(20, Y0, 107, Y1, "WHITE"); p.rect(34, 7, 107, 22, "INK"); p.rect(20, 27, 107, Y1, "BLUE")
    p.path("M20,0 H46 Q38,7 34,14 L28,27 H20Z", "YELLOW"); p.path("M20,0 H41 Q34,6 30,13 L25,23 H20Z", "INK")
    _door(p, 47, "YELLOW", 6); p.rect(68, WT, 83, WB, "WHITE", 1); p.unclip(); p.path(d, w=2)

STAR = ((1.50, 62), (1.38, 88), 0, 2112)
CITY = ((1.45, 64), (1.16, 90), 0, 2130)
TRAINS = {   # folder: (function, title, background, title ink, portrait (scale, x), landscape (scale, x), cut-out x0, x1)
    "class395-southeastern":   (class395, "Margate", "PASTEL", "INK", (1.38, 62), (1.10, 90), 0, 2178),
    "class707-southeastern":   (class707, "Hayes", "ROOF", "MIDNIGHT", *CITY),
    "class377-southeastern":   (class377, "Maidstone", "CREAM", "INK", *STAR),
    "class171-southern":       (class171, "Uckfield", "FOREST", "CREAM", (1.45, 62), (1.08, 90), *TURBO_CUT),
    "class387-southern":       (class387_southern, "Eastbourne", "GREEN", "WHITE", *STAR),
    "class387-gatwick-express": (class387_gatwick, "Gatwick", "WHITE", "RED", *STAR),
    "class387-great-northern": (class387_great_northern, "King’s Lynn", "NAVY", "WHITE", *STAR),
    "class379-great-northern": (class379, "Cambridge", "SKY", "WHITE", *STAR),
    "class717-great-northern": (class717, "Moorgate", "BLUE", "WHITE", *CITY),
    "class710-overground":     (class710, "Chingford", "RED", "WHITE", (1.46, 64), (1.16, 90), *AVENTRA_CUT),
}
END = (22, 87)
def _white(door, line="ORANGE"): return lambda p: star(p, "WHITE", "WHITE", gangway=True, door=door, line=line)
TOYS = {
    "class395-southeastern":   (toy_395, *FAST),
    "class707-southeastern":   (lambda p: toy_city(p, "MIDNIGHT", "SKY", "YELLOW", "WHITE"), *END),
    "class377-southeastern":   (lambda p: star(p, "MIDNIGHT", "MIDNIGHT", gangway=True, body="MIDNIGHT", door="SKY", line="YELLOW", win="WHITE"), *END),
    "class171-southern":       (toy_turbo, *END),
    "class387-southern":       (_white("BLUE"), *END),
    "class387-gatwick-express": (lambda p: star(p, "RED", "RED", gangway=True, body="RED", door="WHITE", line="RED", win="WHITE"), *END),
    "class387-great-northern": (_white("GREEN"), *END),
    "class379-great-northern": (_white("MIDNIGHT", "YELLOW"), *END),
    "class717-great-northern": (lambda p: toy_city(p, "WHITE", "SKY", "WHITE", line="ORANGE"), *END),
    "class710-overground":     (toy_aventra, *END),
}
