"""Batch 11: famous trains of the world. They are never on a British departure board, so they have no class.

The shapes come from the sizes in the sources (see notes.md). There are no logos and no company names on them.
"""
import trains as T
from more_trains import _curve, _frame, _panto, chimney, rod, weight, wheel
from trainart import Pen

def coal(p, x0, x1, y, h):
    w = x1-x0; p.path(f"M{x0},{y} L{x0+w*.14:.0f},{y-h*.7:.0f} L{x0+w*.36:.0f},{y-h} L{x0+w*.56:.0f},{y-h*.72:.0f} L{x0+w*.8:.0f},{y-h*.95:.0f} L{x1},{y}Z", "INK", 5)
def smokebox(p, x0, x1, y0, y1): p.rect(x0, y0, x1, y1, "INK", 8, 9); p.path(f"M{x0},{y0+32} Q{x0-18},{(y0+y1)/2:.0f} {x0},{y1-32}Z", "BAND", 6)
def coupling(p, xs, r, w):
    y = 384-r+r*.27; rod(p, xs[0], y, xs[-1], y, w)
    for x in xs: p.circ(x, y, 13, "SHINE", 5)
def ng_rear(p, x, y): p.rect(x, y-9, x+26, y+9, "STEEL", 3, 5); p.rect(x+26, y-18, x+38, y+18, "ROOF", 4, 5)
def narrow_coach(p, x, low, up, roof, w, y0):
    """Small coaches behind a narrow gauge engine."""
    for a in (x, x+w+50, x+2*w+100, x+3*w+150):
        p.link(a-64, a+30, 294)
        p.path(f"M{a+20},284 H{a+w-20} V308 H{a+20}Z", "INK")
        for c in (a+110, a+230, a+w-230, a+w-110): p.circ(c, 344, 40, "INK"); p.circ(c, 344, 26, "SHINE"); p.circ(c, 344, 12, "INK")
        p.rect(a, y0+20, a+w, 288, low, 8, 9); p.rect(a+8, y0+44, a+w-8, 180, up, 4)
        p.path(f"M{a-10},{y0+30} Q{a-6},{y0} {a+34},{y0-4} H{a+w-34} Q{a+w+6},{y0} {a+w+10},{y0+30}Z", roof, 7)
        for q in range(int(a)+34, int(a+w)-130, 146): p.glass(q, y0+54, q+118, 170, 8, 6)

# ---- parts --------------------------------------------------------------------------------------
def small(fn, top, room=410):
    """The same drawing, smaller, with the wheels on the rail: for trains that are higher than the space of a cut-out."""
    s = round(room/(384-top), 3)
    def shapes():
        rail, rest = fn().split("/>", 1)
        return f'{rail}/><g transform="translate(0,{384*(1-s):.2f}) scale({s})">{rest}</g>'
    return shapes, s

def cut(fn, top, title, bg, ink, portrait, landscape, x0, x1, room=410):
    shapes, s = small(fn, top, room); return shapes, title, bg, ink, portrait, landscape, round(x0*s), round(x1*s)

def hull(nose, end, top, low, pairs, up=290):
    """Outline of a fast train with panels down to `low` and a gap for each bogie. nose: path from the roof to the bottom of the front."""
    d = f"M{end},{top} {nose} "
    for a, b in pairs: d += f"H{a-96} L{a-78},{up} H{b+78} L{b+96},{low} "
    return d+f"H{end}Z"

def start(p, body, f, pairs, r=46):
    for a, b in pairs: p.bogie(a, b, r)
    p.path(body, f, 12); p.clip(body)
def end(p, body): p.unclip(); p.path(body, w=9)

def door(p, x, f, w=88, y0=70, y1=286, g=(92, 178), r=8):
    p.rect(x, y0, x+w, y1, f, 8, 5); p.glass(x+w/2-20, g[0], x+w/2+20, g[1], r, 5); p.button(x+w+14, 134)

def row(p, xs, w, y0, y1, r=12):
    for x in xs: p.glass(x, y0, x+w, y1, r, 6)

def rack(p):
    """The rail with teeth, between the two other rails."""
    for x in range(110, 5200, 30): p.rect(x, 371, x+15, 386, "STEEL")

def next_car(p, x, top, low, f, paint, wheels=(190, 440), r=46):
    """The first part of the next vehicle."""
    if not T.FOLLOW: return
    p.bogie(x+wheels[0], x+wheels[1], r); b = f"M{x},{low} V{top+22} Q{x},{top} {x+22},{top} H5200 V{low}Z"
    p.path(b, f, 12); p.clip(b); paint(p, x); p.unclip(); p.path(b, w=9)

def pod(p, x, y, w=300, f="PALE"): p.path(f"M{x},{y} L{x+14},{y-14} H{x+w} L{x+w+14},{y}Z", f, 6)

# ---- Japan --------------------------------------------------------------------------------------
def shinkansen_0():
    """The first bullet train: a short round nose, white with two blue bands."""
    p = Pen(); p.rail(); W = ((420, 670), (1960, 2210)); E = 2515
    B = hull("H520 C430,8 372,26 318,72 L262,120 C170,132 92,166 66,212 C54,236 54,262 62,284 L84,336 Q90,344 104,344", E, 8, 336, W)
    start(p, B, "WHITE", W)
    p.rect(420, 0, E+10, 44, "ROOF")
    p.path(f"M{E+10},92 H440 L330,150 L214,170 Q170,186 158,216 L250,206 Q330,196 400,194 H{E+10}Z", "BLUE")          # upper band: it goes to the lamps
    p.path(f"M20,286 H60 Q200,286 330,270 H{E+10} V350 H20Z", "BLUE")
    p.path("M54,206 C44,232 46,262 60,284 H92 C74,262 76,228 100,190Z", "PALE", 5)                                   # the round cap on the nose
    end(p, B)
    p.path("M326,76 L380,36 Q398,26 424,26 H436 L386,118 H280Z", "INK", 5); p.path("M344,84 L388,46 L404,40 L366,108 H316Z", "GLASS"); p.path("M372,60 L390,47 L352,108 H334Z", "SHINE")
    p.path("M160,210 L186,184 L236,176 L240,194 Q196,200 176,214Z", "INK", 4); p.circ(204, 191, 8, "WHITE")
    p.path("M430,104 H474 V170 H404Z", "GLASS", 6)
    p.rect(520, 66, 596, 282, "WHITE", 8, 5); p.rect(523, 94, 593, 194, "BLUE"); p.rect(523, 270, 593, 280, "BLUE"); p.glass(540, 104, 576, 176, 6, 5); p.rect(530, 206, 536, 226, "INK", 2)
    row(p, range(660, 2250, 160), 128, 106, 180, 14)
    door(p, 2310, "WHITE", 84, 66, 282, (104, 178)); p.line(760, 290, 1870, 290, 4)
    for x in range(700, 2300, 230): p.rect(x, -4, x+150, 10, "ROOF", 5, 5)
    p.bellows(E, 44, 30, 296)
    def paint(p, x): p.rect(x, 0, 5200, 44, "ROOF"); p.rect(x, 92, 5200, 194, "BLUE"); p.rect(x, 270, 5200, 350, "BLUE")
    next_car(p, E+44, 8, 300, "WHITE", paint)
    if T.FOLLOW: row(p, range(2760, 4900, 160), 128, 106, 180, 14)
    return "".join(p.o)

def shinkansen_n700s():
    """White with two thin blue lines. The nose has wide shoulders and is very long."""
    p = Pen(); p.rail(); W = ((560, 810), (2160, 2410)); E = 2735
    B = hull("H1060 C950,24 874,40 800,76 L690,132 C600,158 430,172 300,196 C180,220 84,248 58,286 Q48,304 56,326 Q62,342 84,342", E, 24, 342, W)
    start(p, B, "WHITE", W)
    p.rect(1040, 0, E+10, 50, "PALE")
    p.path(f"M{E+10},204 H1040 C800,204 560,214 330,244 L300,256 C560,232 800,224 1040,224 H{E+10}Z", "BLUE"); p.rect(1040, 234, E+10, 242, "BLUE")
    p.path("M1050,234 H1040 C820,234 620,240 450,254 L440,262 C620,248 820,242 1040,242 H1050Z", "BLUE")
    p.path(f"M20,316 H{E+10} V350 H20Z", "ROOF"); end(p, B)
    p.path("M700,130 L806,78 C860,54 900,44 956,38 L900,76 L800,140 Q744,152 686,152Z", "INK", 5); p.path("M764,124 L842,82 L880,70 L804,126 L746,138Z", "GLASS"); p.path("M800,106 L842,83 L786,132 L764,136Z", "SHINE")
    p.path("M214,232 L300,204 L424,186 L420,198 L300,220 L226,240Z", "INK", 4); p.path("M300,212 L386,198 L300,214 L252,226Z", "WHITE")
    p.path("M60,296 Q170,268 420,262", w=4)
    p.path("M958,98 Q966,88 980,88 H1012 V166 H924Z", "GLASS", 6)
    row(p, range(1230, 2440, 122), 84, 100, 172, 14)
    for x in (1070, 2580): door(p, x, "WHITE", 90, 66, 294); p.rect(x+3, 204, x+87, 224, "BLUE"); p.rect(x+3, 234, x+87, 242, "BLUE")
    p.line(60, 316, 460, 316, 4); p.line(910, 316, 2060, 316, 4)
    for x in (1300, 1900): pod(p, x, 24, 380)
    p.bellows(E, 40, 44, 300)
    def paint(p, x): p.rect(x, 0, 5200, 50, "PALE"); p.rect(x, 204, 5200, 224, "BLUE"); p.rect(x, 234, 5200, 242, "BLUE")
    next_car(p, E+40, 24, 310, "WHITE", paint)
    if T.FOLLOW: row(p, range(2960, 4900, 122), 84, 100, 172, 14)
    return "".join(p.o)

def shinkansen_e5():
    """Green above, white below, a pink line between them. The nose is 15 metres long."""
    p = Pen(); p.rail(); W = ((620, 870), (2070, 2320)); E = 2650
    B = hull("H1500 C1380,20 1290,34 1200,66 L1080,116 C1020,146 960,158 860,170 C600,196 260,214 110,262 C64,280 50,296 54,316 Q58,342 86,342", E, 20, 342, W)
    start(p, B, "WHITE", W)
    p.path(f"M20,300 C160,262 420,250 700,236 C900,226 1050,214 1300,214 H{E+10} V0 H20Z", "GREEN")
    p.path(f"M20,300 C160,262 420,250 700,236 C900,226 1050,214 1300,214 H{E+10} V230 H1300 C1050,230 900,240 700,250 C420,264 200,272 40,312Z", "ROSE")
    p.path(f"M20,320 H{E+10} V350 H20Z", "ROOF"); end(p, B)
    p.path("M1086,116 L1206,66 C1260,48 1300,38 1352,34 L1290,74 L1190,130 Q1130,146 1060,146Z", "INK", 5); p.path("M1150,114 L1238,72 L1286,58 L1196,116 L1128,132Z", "GLASS"); p.path("M1194,94 L1238,73 L1176,124 L1152,128Z", "SHINE")
    p.path("M640,206 L760,184 L900,170 L890,184 L760,202 L650,216Z", "INK", 4); p.path("M742,196 L850,180 L760,198 L690,208Z", "WHITE")
    p.path("M1392,98 Q1400,88 1414,88 H1446 V166 H1358Z", "GLASS", 6)
    door(p, 1510, "GREEN", 90, 62, 294); row(p, range(1680, 2400, 122), 84, 98, 172, 14); door(p, 2490, "GREEN", 90, 62, 294)
    for x in (1530, 2510): p.rect(x-17, 214, x+67, 230, "ROSE"); p.rect(x-17, 230, x+67, 290, "WHITE")
    p.line(60, 320, 520, 320, 4); p.line(970, 320, 1970, 320, 4)
    for x in (1700, 2150): pod(p, x, 20, 260, "FOREST")
    p.bellows(E, 40, 40, 300)
    def paint(p, x): p.rect(x, 0, 5200, 214, "GREEN"); p.rect(x, 214, 5200, 230, "ROSE")
    next_car(p, E+40, 20, 310, "WHITE", paint)
    if T.FOLLOW: door(p, 2740, "GREEN", 90, 62, 294); p.rect(2743, 214, 2827, 230, "ROSE"); p.rect(2743, 230, 2827, 290, "WHITE"); row(p, range(2920, 4900, 122), 84, 98, 172, 14)
    return "".join(p.o)

def doctor_yellow():
    """The yellow test train. It has the flat nose of the 700 Series, and few windows."""
    p = Pen(); p.rail(); W = ((560, 810), (2160, 2410)); E = 2735
    B = hull("H980 C880,15 800,34 730,74 L590,150 C500,180 350,188 230,200 C130,212 70,230 56,262 Q48,290 54,320 Q58,342 84,342", E, 15, 342, W)
    start(p, B, "YELLOW", W)
    p.path(f"M{E+10},200 H960 C740,202 520,214 300,232 L276,246 C520,240 740,230 960,230 H{E+10}Z", "BLUE")
    p.path(f"M20,316 H{E+10} V350 H20Z", "ROOF"); end(p, B)
    p.path("M600,146 L736,72 C790,46 830,36 884,30 L830,72 L716,152 Q656,166 580,166Z", "INK", 5); p.path("M672,132 L770,78 L812,64 L722,134 L652,150Z", "GLASS"); p.path("M716,108 L768,79 L704,144 L680,146Z", "SHINE")
    p.path("M128,226 L230,206 L352,198 L340,212 L230,224 L136,236Z", "INK", 4); p.path("M206,218 L306,206 L230,219 L166,227Z", "WHITE")
    p.path("M56,286 Q180,264 420,262", w=4)
    p.path("M878,94 Q886,84 900,84 H936 V164 H842Z", "GLASS", 6)
    door(p, 1000, "YELLOW", 90, 62, 294); p.rect(1003, 200, 1087, 230, "BLUE"); door(p, 2580, "YELLOW", 90, 62, 294); p.rect(2583, 200, 2667, 230, "BLUE")
    row(p, (1230, 1352, 1474, 2040, 2162), 84, 98, 170, 14)
    for x in (1660, 1800): p.rect(x, 86, x+100, 180, "YELLOW", 6, 4); p.line(x+14, 104, x+86, 104, 4); p.line(x+14, 118, x+86, 118, 4)
    p.path("M1240,15 V-6 Q1242,-22 1262,-22 H1390 Q1410,-22 1412,-6 V15Z", "YELLOW", 7); p.rect(1262, -12, 1390, 6, "GLASS", 4, 5)     # a small raised room: people look at the wires from here
    _panto(p, 1900, 16); pod(p, 1530, 15, 240, "ROOF")
    p.line(60, 316, 460, 316, 4); p.line(910, 316, 2060, 316, 4); p.bellows(E, 40, 36, 300)
    def paint(p, x): p.rect(x, 200, 5200, 230, "BLUE")
    next_car(p, E+40, 15, 310, "YELLOW", paint)
    if T.FOLLOW: row(p, (2960, 3082, 3204), 84, 98, 170, 14)
    return "".join(p.o)

# ---- Europe, fast -------------------------------------------------------------------------------
def tgv():
    """The first TGV in its first colours: orange, with a grey band between white lines."""
    p = Pen(); p.rail(); E = 2215; W = ((420, 720), (1560, 1860))
    p.path(f"M300,282 H{E} V312 H300Z", "INK"); p.box(860, 1040, 352, "louvre"); p.box(1056, 1250, 352, "panels"); p.box(1266, 1430, 352, "louvre")
    B = f"M{E},14 H560 C480,16 420,34 366,70 L276,146 C190,166 96,204 66,246 Q52,268 54,296 L62,332 Q66,346 84,346 H270 L300,298 H{E}Z"
    start(p, B, "ORANGE", W, 48)
    p.path(f"M{E+10},80 H560 L470,180 H{E+10}Z", "STEEL"); p.path(f"M{E+10},68 H566 L452,192 H{E+10} V180 H476 L572,80 H{E+10}Z", "WHITE")
    p.rect(560, 0, E+10, 36, "STEEL")
    p.path("M20,300 H330 V360 H20Z", "BAND"); end(p, B)
    p.path("M290,144 L374,72 C420,44 460,32 510,26 L472,72 L396,150 Q330,166 270,162Z", "INK", 5); p.path("M340,130 L410,72 L456,54 L392,132 L322,146Z", "GLASS"); p.path("M374,102 L408,74 L370,140 L346,144Z", "SHINE")
    p.path("M78,240 L150,204 L212,190 L206,214 L150,226 L84,256Z", "INK", 4); p.circ(172, 211, 8, "WHITE"); p.circ(138, 222, 8, "WHITE")
    p.path("M56,282 Q170,262 290,262", w=4)
    p.path("M520,96 H556 V166 H478Z", "GLASS", 6)
    p.rect(610, 60, 696, 286, "ORANGE", 6, 6); p.glass(632, 84, 674, 164, 6, 5); p.rect(620, 196, 626, 216, "INK", 2)
    for a in (780, 1010, 1240, 1470):
        p.rect(a, 90, a+200, 170, "BAND", 4, 5)
        for y in (106, 122, 138, 154): p.line(a+14, y, a+186, y, 4, "SHINE")
    p.rect(1960, 60, 2060, 286, "ORANGE", 6, 6); p.line(300, 288, E, 288, 5)
    p.path("M800,12 L814,-6 H1300 L1314,12Z", "STEEL", 6); _panto(p, 1600, 14)
    p.bellows(E, 34, 40, 290)
    def paint(p, x): p.rect(x, 0, 5200, 36, "STEEL"); p.rect(x, 68, 5200, 192, "WHITE"); p.rect(x, 80, 5200, 180, "STEEL")
    T.articulated(p, E+34, 4119, 14, 298, "ORANGE", paint, (71, 371), 48)               # the app mirrors the first carriage to make the second one
    if T.FOLLOW: p.rect(2290, 60, 2380, 286, "ORANGE", 6, 6); p.glass(2314, 88, 2356, 168, 6, 5); row(p, [a for a in range(2430, 5000, 190) if not 3940 < a < 4140], 150, 92, 168, 12)
    return "".join(p.o)

def ice3():
    """Pale grey with a red line and a long black band of windows. The nose is one smooth curve."""
    p = Pen(); p.rail(); E = 2583; W = ((420, 670), (2010, 2260))
    B = hull("H700 C540,0 420,34 320,104 C210,176 100,226 66,272 Q50,294 54,318 Q58,344 84,344", E, 0, 340, W)
    start(p, B, "PALE", W)
    p.rect(660, -5, E+10, 26, "ROOF")
    p.path(f"M{E+10},228 H640 C440,228 260,246 60,292 V310 C260,262 440,246 640,246 H{E+10}Z", "RED")
    p.path(f"M{E+10},82 H640 Q612,82 590,104 L536,164 Q520,184 552,184 H{E+10}Z", "INK")
    p.path(f"M20,318 H{E+10} V350 H20Z", "STEEL"); end(p, B)
    p.path("M324,106 C410,44 500,16 600,12 C560,40 500,90 440,134 C390,166 330,176 238,170Z", "INK", 5); p.path("M352,112 C410,70 460,46 520,34 C480,70 430,108 390,130 C360,146 330,152 296,152Z", "GLASS"); p.path("M400,82 L446,56 L366,140 L334,148Z", "SHINE")
    p.path("M104,248 L190,204 L236,194 L230,214 L176,236 L104,260Z", "INK", 4); p.path("M150,236 L214,208 L176,230 L134,244Z", "WHITE")
    door(p, 700, "PALE", 92, 60, 292, (84, 180), 20); row(p, range(860, 2300, 180), 150, 94, 172, 10); door(p, 2380, "PALE", 92, 60, 292, (84, 180), 20)
    for x in (700, 2380): p.rect(x+3, 228, x+89, 246, "RED")
    p.line(60, 318, 330, 318, 4); p.line(770, 318, 1910, 318, 4)
    for x in (1000, 1500): pod(p, x, 0, 320, "ROOF")
    p.bellows(E, 36, 24, 296)
    def paint(p, x): p.rect(x, -5, 5200, 26, "ROOF"); p.rect(x, 228, 5200, 246, "RED"); p.rect(x+130, 82, 5200, 184, "INK")
    next_car(p, E+36, 0, 308, "PALE", paint)
    if T.FOLLOW: row(p, range(2770, 5000, 180), 150, 94, 172, 10)
    return "".join(p.o)

def frecciarossa():
    """The red arrow: red, a black band of windows, a silver band and a dark roof."""
    p = Pen(); p.rail(); E = 2510; W = ((430, 710), (1920, 2200))
    B = hull("H760 C620,-4 500,18 410,66 L250,166 C160,206 88,244 64,276 Q48,298 54,322 Q60,346 86,346", E, -4, 340, W)
    start(p, B, "RED", W, 47)
    p.path(f"M{E+10},-10 H700 L640,30 H{E+10}Z", "STEEL")
    p.path(f"M{E+10},78 H690 V180 H{E+10}Z", "INK"); p.path(f"M{E+10},190 H1080 L960,268 H{E+10}Z", "ROOF")
    p.path(f"M20,316 H{E+10} V350 H20Z", "BAND"); end(p, B)
    p.path("M256,166 L416,66 C480,34 540,18 620,12 L560,60 L430,150 Q350,182 226,184Z", "INK", 5); p.path("M330,148 L450,72 L530,42 L420,132 L312,164Z", "GLASS"); p.path("M392,108 L448,74 L372,152 L336,158Z", "SHINE")
    p.path("M96,254 L180,212 L262,198 L250,216 L180,236 L104,266Z", "INK", 4); p.path("M146,240 L236,206 L184,230 L130,250Z", "WHITE")
    p.path("M54,300 Q170,278 330,280", w=4)
    p.path("M640,96 H690 V166 H578Z", "GLASS", 6)
    for x in (790, 2330): p.rect(x-6, 56, x+98, 292, "WHITE", 10); door(p, x, "RED", 92, 62, 290, (86, 176), 8)
    row(p, range(960, 2200, 190), 158, 92, 168, 10)
    p.line(60, 316, 330, 316, 4); p.line(810, 316, 1820, 316, 4)
    pod(p, 1050, -4, 380, "STEEL")
    pod(p, 1620, -4, 420, "STEEL")
    p.bellows(E, 36, 20, 296)
    def paint(p, x): p.rect(x, -10, 5200, 30, "STEEL"); p.rect(x+130, 78, 5200, 180, "INK"); p.rect(x+130, 190, 5200, 268, "ROOF")
    next_car(p, E+36, -4, 308, "RED", paint)
    if T.FOLLOW: row(p, range(2710, 5000, 190), 158, 92, 168, 10)
    return "".join(p.o)

# ---- Switzerland, narrow gauge ------------------------------------------------------------------
def glass_car(p, x, w, band="WHITE", y=250):
    """A red coach with windows that go up into the roof."""
    if not T.FOLLOW: return
    p.path(f"M{x+20},284 H{x+w-20} V310 H{x+20}Z", "INK"); p.box(x+620, x+w-620, 342, "panels")
    for a in (x+170, x+w-350): p.bogie(a, a+180, 38)
    b = f"M{x},290 V80 Q{x+4},34 {x+60},30 H{x+w-60} Q{x+w-4},34 {x+w},80 V290Z"
    p.path(b, "RED", 11); p.clip(b); p.rect(x, y-34, x+w, y, band); p.unclip()
    for a in (x+24, x+w-104): p.rect(a, 62, a+80, 284, "RED", 6, 5); p.glass(a+18, 86, a+62, 176, 6, 5)
    n = round((w-280)/200); q = (w-260)/n
    for i in range(n):
        a = x+132+i*q; p.path(f"M{a:.0f},200 V62 Q{a:.0f},38 {a+22:.0f},38 H{a+q-32:.0f} Q{a+q-10:.0f},38 {a+q-10:.0f},62 V200Z", "GLASS", 6)
        p.line(a, 98, a+q-10, 98, 5); p.path(f"M{a+70:.0f},104 h26 l-34,92 h-26Z", "SHINE"); p.path(f"M{a+92:.0f},42 h24 l-18,52 h-24Z", "SHINE")
    p.path(b, w=9); p.rect(x+w, 70, x+w+36, 280, "STEEL", 2, 6)

def glacier_express():
    """A red mountain engine with a cab at each end, and coaches with a glass roof."""
    p = Pen(); p.rail(); rack(p); E = 1478
    p.path(f"M90,284 H{E-90} V312 H90Z", "INK"); p.box(600, 880, 350, "panels")
    p.bogie(300, 560, 48); p.bogie(E-560, E-300, 48)
    for s, x in ((1, 0), (-1, E)):
        q = sorted((x+s*24, x+s*60)); p.rect(q[0], 286, q[1], 302, "STEEL", 2, 5); q = sorted((x+s*12, x+s*26)); p.rect(q[0], 272, q[1], 316, "ROOF", 4, 5)
    B = f"M140,18 H{E-140} Q{E-112},18 {E-104},44 L{E-58},176 V292 Q{E-58},304 {E-70},304 H70 Q58,304 58,292 V176 L104,44 Q112,18 140,18Z"
    p.path(B, "RED", 12); p.clip(B); p.rect(0, 0, E, 48, "ROOF"); p.rect(0, 282, E, 310, "STEEL"); p.rect(430, 214, 1050, 236, "WHITE")
    for t in (lambda x: x, lambda x: E-x): p.path(f"M{t(20)},60 H{t(176)} L{t(132)},172 H{t(20)}Z", "INK")
    p.unclip(); p.path(B, w=9)
    p.path(f"M{E-122},70 H{E-158} L{E-118},162 H{E-86}Z", "GLASS"); p.path("M122,70 H158 L118,162 H86Z", "GLASS"); p.path("M140,70 h12 l-40,92 h-12Z", "SHINE"); p.circ(80, 222, 10, "WHITE", 5); p.path("M40,316 H150 L130,346 H56Z", "BAND", 6)
    for t in (lambda x: x, lambda x: E-x):
        q = lambda a, b: sorted((t(a), t(b)))
        a, b = q(200, 268); p.glass(a, 74, b, 158, 6, 6); a, b = q(300, 376); p.rect(a, 62, b, 278, "RED", 4, 5); a, b = q(316, 360); p.glass(a, 80, b, 156, 4, 5)
        for x in (290, 386): p.line(t(x), 176, t(x), 268, 5, "ROOF")
    for a in (440, 600, 760, 920):
        p.rect(a, 76, a+130, 160, "STEEL", 4, 6)
        for y in (92, 108, 124, 140): p.line(a+12, y, a+118, y, 4)
    pod(p, 520, 18, 240, "ROOF"); _panto(p, 980, 18); p.line(100, 48, E-100, 48, 5)
    if T.FOLLOW: p.link(E-20, E+60, 294)
    glass_car(p, E+34, 1850); glass_car(p, E+34+1886, 1850)
    return "".join(p.o)

def bernina_express():
    """The red Allegra train, and coaches with a glass roof."""
    p = Pen(); p.rail(); E = 1645
    p.path(f"M260,284 H{E} V310 H260Z", "INK"); p.box(560, 760, 346, "panels"); p.box(780, 960, 350, "louvre"); p.box(976, 1080, 346, "vent")
    B = f"M{E},30 H330 C260,30 214,44 184,82 L92,206 Q66,240 64,272 V316 Q64,344 90,344 H236 L262,292 H{E}Z"
    start(p, B, "RED", ((330, 510), (1190, 1370)), 42)
    p.rect(300, 20, E+10, 56, "ROOF"); p.path(f"M{E+10},90 H400 L346,186 H{E+10}Z", "BAND"); p.path(f"M{E+10},222 H330 L316,240 H{E+10}Z", "WHITE"); p.path("M20,316 H300 V350 H20Z", "STEEL")
    p.unclip(); p.path(B, w=9)
    p.path("M106,190 L190,82 C212,58 246,48 300,46 L262,84 L186,196 Q140,208 98,206Z", "INK", 5); p.path("M150,178 L216,92 L262,70 L186,176 L138,188Z", "GLASS"); p.path("M186,132 L216,93 L174,182 L152,184Z", "SHINE")
    p.path("M78,236 L124,224 L148,228 L138,248 L78,256Z", "INK", 4); p.circ(98, 243, 6, "WHITE"); p.circ(122, 239, 6, "WHITE")
    p.rect(28, 296, 66, 318, "STEEL", 3, 6)
    p.path("M318,100 H352 V178 H272Z", "GLASS", 6)
    row(p, (430, 580, 730), 128, 98, 178, 12)
    p.doors(900, 150, "RED", 72, 284, None, (96, 200), 40, 16); row(p, (1090, 1240, 1390), 128, 98, 178, 12); p.glass(1540, 98, 1610, 178, 12, 6); p.line(262, 288, E, 288, 5)
    pod(p, 520, 30, 280, "ROOF"); _panto(p, 1240, 30); p.bellows(E, 36, 62, 284)
    glass_car(p, E+36, 1760); glass_car(p, E+36+1796, 1760)
    return "".join(p.o)

def gornergrat():
    """The newest train: orange, a large black curve with the windows, and a silver line round it. It climbs on a rail with teeth."""
    p = Pen(); p.rail(); rack(p); E = 1700
    p.path(f"M110,288 H{E} V314 H110Z", "ROOF", 6); p.box(700, 930, 346, "panels"); p.box(950, 1090, 346, "louvre")
    B = f"M{E},16 H250 C190,16 160,30 142,64 L82,196 Q64,234 64,262 V300 Q64,318 84,318 H{E}Z"
    start(p, B, "ORANGE", ((330, 540), (1330, 1540)), 42)
    p.path(f"M{E+10},206 H1180 C1000,206 980,258 800,258 H440 C340,258 330,214 280,214 H20 V20 H330 L300,48 H{E+10}Z", "PALE")
    p.path(f"M{E+10},192 H1180 C990,192 970,244 800,244 H440 C350,244 340,200 280,200 H20 V20 H340 L312,62 H{E+10}Z", "INK")
    p.rect(320, 10, E+10, 34, "STEEL"); p.unclip(); p.path(B, w=9)
    p.path("M108,180 L166,60 Q176,42 206,42 H226 L166,186Z", "GLASS"); p.path("M150,136 L190,50 H212 L160,170Z", "SHINE")
    p.path("M78,232 H128 L120,252 H72Z", "INK", 4); p.circ(100, 242, 7, "WHITE"); p.path("M44,318 H190 L170,346 H60Z", "ROOF", 6)
    p.path("M262,70 H318 V184 H212Z", "GLASS", 5)
    row(p, (354,), 160, 74, 186, 10)
    p.doors(560, 170, "ORANGE", 66, 304, None, (84, 236), 48, 16)
    p.glass(752, 72, 912, 232, 10, 6); p.glass(934, 72, 1094, 184, 10, 6); row(p, (1116, 1296, 1476), 158, 74, 180, 10)
    pod(p, 520, 16, 260, "ROOF")
    for x in (900, 1060): p.line(x, 14, x+60, -16, 7); p.line(x+44, -18, x+78, -18, 8)                         # two collectors: there are two wires
    p.bellows(E, 40, 40, 300)
    if T.FOLLOW:
        x = E+40; p.path(f"M{x},288 H{x+1660} V314 H{x}Z", "ROOF", 6); p.bogie(x+160, x+370, 42); p.bogie(x+1160, x+1370, 42)
        b = f"M{x},16 H{x+1450} C{x+1510},16 {x+1540},30 {x+1558},64 L{x+1618},196 Q{x+1636},234 {x+1636},262 V318 H{x}Z"
        p.path(b, "ORANGE", 12); p.clip(b); p.rect(x, 48, x+1700, 206, "PALE"); p.rect(x, 62, x+1700, 192, "INK"); p.rect(x, 10, x+1380, 34, "STEEL"); p.unclip(); p.path(b, w=9)
        row(p, (x+50, x+230, x+410, x+590, x+950, x+1130), 158, 74, 180, 10); p.doors(x+768, 164, "ORANGE", 66, 304, None, (84, 236), 46, 16)
    return "".join(p.o)

def jungfrau():
    """A red mountain train. Most of its line is in a tunnel."""
    p = Pen(); p.rail(); rack(p); E = 1560
    p.path(f"M110,286 H{E} V312 H110Z", "INK"); p.box(640, 860, 346, "panels"); p.box(880, 1040, 346, "louvre")
    B = f"M{E},20 H196 C160,20 138,32 126,62 L78,184 Q64,220 64,250 V288 Q64,304 80,304 H{E}Z"
    start(p, B, "RED", ((300, 500), (1200, 1400)), 42)
    p.rect(200, 10, E+10, 48, "ROOF"); p.path(f"M20,226 H{E+10} V240 H20Z", "YELLOW"); p.rect(20, 278, E+10, 310, "STEEL")
    p.path("M20,20 H214 L150,186 H20Z", "INK"); p.unclip(); p.path(B, w=9)
    p.path("M100,176 L146,58 Q152,44 168,44 H186 L138,176Z", "GLASS"); p.path("M138,132 L170,52 H182 L146,154Z", "SHINE")
    p.circ(92, 212, 9, "WHITE", 5); p.path("M44,306 H170 L150,340 H62Z", "BAND", 6)
    p.path("M236,76 H286 V174 H198Z", "GLASS", 6)
    p.doors(330, 160, "RED", 62, 276, None, (84, 190), 46, 15)
    p.glass(530, 70, 700, 182, 12, 6); p.glass(724, 70, 894, 182, 12, 6); p.doors(930, 160, "RED", 62, 276, None, (84, 190), 46, 15)
    p.glass(1126, 70, 1296, 182, 12, 6); p.glass(1320, 70, 1490, 182, 12, 6)
    pod(p, 420, 20, 240, "ROOF")
    for x in (900, 1060): p.line(x, 16, x+60, -14, 7); p.line(x+44, -16, x+78, -16, 8)                          # two collectors: there are two wires
    p.bellows(E, 40, 46, 288)
    def paint(p, x): p.rect(x, 10, 5200, 48, "ROOF"); p.rect(x, 226, 5200, 240, "YELLOW"); p.rect(x, 278, 5200, 310, "STEEL")
    next_car(p, E+40, 20, 304, "RED", paint, (180, 380), 42)
    if T.FOLLOW:
        p.glass(1650, 70, 1820, 182, 12, 6); p.glass(1844, 70, 2014, 182, 12, 6); p.doors(2050, 160, "RED", 62, 276, None, (84, 190), 46, 15); p.glass(2246, 70, 2416, 182, 12, 6)
    return "".join(p.o)

# ---- the Orient Express -------------------------------------------------------------------------
def sleeping_car(p, x, dining=False):
    """A coach of 1929. Night blue with gold lines; a dining car is cream at the windows."""
    n = 2350; X = lambda v: x+v
    p.path(f"M{X(60)},276 H{X(n-60)} V294 H{X(60)}Z", "INK"); p.path(f"M{X(700)},290 L{X(820)},340 H{X(1530)} L{X(1650)},290", w=9)
    for a in (820, 1175, 1530): p.line(X(a), 290, X(a), 338, 7)
    p.box(X(900), X(1080), 334, "panels", 290); p.box(X(1270), X(1450), 334, "panels", 290)
    for a in (230, 1830): p.bogie(X(a), X(a+290), 48)
    for a in (-22, n): p.rect(X(a), 40, X(a+22), 270, "STEEL", 2, 6)
    for a in (-52, n-30): p.rect(X(a), 284, X(a+82), 298, "INK", 3)          # the coupling
    b = f"M{X(0)},278 V46 C{X(10)},18 {X(50)},2 {X(120)},0 H{X(n-120)} C{X(n-50)},2 {X(n-10)},18 {X(n)},46 V278Z"
    p.path(b, "MIDNIGHT", 12); p.clip(b); p.rect(X(-5), -5, X(n+5), 42, "WHITE")
    if dining: p.rect(X(-5), 76, X(n+5), 190, "IVORY")
    p.unclip(); p.line(X(4), 42, X(n-4), 42, 6)
    for y in (58, 200, 262): p.line(X(130), y, X(n-130), y, 4, "YELLOW")
    for a in (30, n-112):
        p.rect(X(a), 52, X(a+82), 274, "MIDNIGHT", 3, 5); p.glass(X(a+18), 84, X(a+64), 176, 4, 5); p.line(X(a+72), 200, X(a+72), 228, 4, "YELLOW")
    k = 9 if dining else 12; q = (n-300)/k; w = q-(40 if dining else 62)
    for i in range(k):
        a = X(150+i*q+(q-w)/2); p.rect(a, 84, a+w, 180, "GLASS", 6, 6); p.line(a+3, 108, a+w-3, 108, 4)
        p.path(f"M{a+4:.0f},110 h22 q-4,40 -22,54Z", "IVORY"); p.path(f"M{a+w-4:.0f},110 h-22 q4,40 22,54Z", "IVORY"); m = a+w/2
        p.path(f"M{m-13:.0f},150 l6,-20 h14 l6,20Z", "ORANGE", 3); p.rect(m-2, 151, m+2, 176, "YELLOW")
    for a in (620, 1175, 1730): p.line(X(a-110), 226, X(a+110), 226, 5, "YELLOW"); p.line(X(a-70), 242, X(a+70), 242, 3, "YELLOW")
    p.circ(X(900), 231, 17, "YELLOW", 4); p.circ(X(1450), 231, 17, "YELLOW", 4)                                     # plain brass discs, not the real badge
    for a in range(220, n-160, 210): p.rect(X(a), 12, X(a+52), 28, "PALE", 5, 4)
    p.path(b, w=9)

def orient_express():
    p = Pen(); p.rail(-60, 5200); sleeping_car(p, 40)
    if T.FOLLOW: sleeping_car(p, 40+2394, True)
    return "".join(p.o)

# ---- China --------------------------------------------------------------------------------------
def maglev():
    """No wheels: the train holds the edges of a concrete track and floats."""
    p = Pen(); p.rail(); E = 2700
    p.path("M20,336 H5200 V384 H20Z", "ROOF", 8)
    for x in range(700, 5200, 600): p.line(x, 340, x, 380, 4)
    B = f"M{E},-2 H760 C600,-2 470,22 370,76 L220,170 C130,218 74,246 62,284 Q56,316 84,320 H130 Q150,322 156,340 L164,362 H{E}Z"
    p.path(B, "WHITE", 12); p.clip(B)
    p.path(f"M{E+10},84 H700 Q672,84 650,106 L590,166 Q576,182 606,182 H{E+10}Z", "INK")
    p.path(f"M20,296 H{E+10} V370 H20Z", "ROOF"); p.rect(720, -10, E+10, 24, "PALE"); p.unclip(); p.path(B, w=9)
    p.path("M222,172 L374,78 C456,34 546,14 640,8 C596,44 540,92 470,136 C420,166 350,184 220,182Z", "INK", 5)
    p.path("M268,164 L390,88 C450,54 510,38 566,30 C520,68 480,96 440,122 C400,146 350,162 268,168Z", "GLASS"); p.path("M400,88 L456,60 L366,152 L326,160Z", "SHINE")
    p.path("M98,254 L176,212 L222,206 L214,224 L160,246 L100,268Z", "INK", 4); p.path("M140,240 L202,212 L166,234 L126,250Z", "WHITE")
    p.line(130, 296, E, 296, 5); p.line(168, 330, E, 330, 4)
    for x in range(420, E, 310): p.line(x, 298, x, 360, 5)
    for x in (770, 2520): door(p, x, "WHITE", 96, 54, 290, (82, 180), 12)
    row(p, range(940, 2440, 190), 158, 94, 172, 14)
    p.bellows(E, 36, 24, 330)
    if T.FOLLOW:
        b = "M2736,362 V20 Q2736,-2 2758,-2 H5200 V362Z"; p.path(b, "WHITE", 12); p.clip(b); p.rect(2736, 84, 5200, 182, "INK"); p.rect(2736, 296, 5200, 370, "ROOF"); p.unclip(); p.path(b, w=9)
        p.line(2740, 296, 5200, 296, 5); p.line(2740, 330, 5200, 330, 4); row(p, range(2790, 5000, 190), 158, 94, 172, 14)
    return "".join(p.o)

# ---- North America ------------------------------------------------------------------------------
def acela():
    """The first Acela: grey with a blue roof and a red line at the bottom."""
    p = Pen(); p.rail(); E = 2122; W = ((430, 715), (1500, 1785))
    p.path(f"M300,282 H{E} V310 H300Z", "INK"); p.box(850, 1060, 350, "panels"); p.box(1076, 1230, 350, "louvre"); p.box(1246, 1370, 350, "vent")
    B = f"M{E},-4 H560 C510,-4 476,8 450,36 L372,126 L150,192 Q92,212 76,244 Q64,268 62,300 V326 Q62,346 82,346 H280 L306,296 H{E}Z"
    start(p, B, "ROOF", W, 51)
    p.path(f"M20,-10 H{E+10} V56 H620 C540,58 500,92 452,142 L372,168 L60,262 V-10Z", "NAVY")
    p.path(f"M20,276 H{E+10} V292 H20Z", "RED"); p.path("M20,306 H320 V360 H20Z", "BAND"); p.unclip(); p.path(B, w=9)
    p.path("M376,122 L456,36 Q474,18 506,16 H540 L452,140 L388,160 Q356,150 376,122Z", "INK", 5); p.path("M400,124 L468,46 Q480,34 510,32 L438,130 L404,140Z", "GLASS"); p.path("M432,94 L470,50 H484 L428,130 L414,134Z", "SHINE")
    p.path("M100,226 L186,196 L200,212 L180,234 L96,254Z", "INK", 4); p.circ(126, 232, 9, "WHITE"); p.circ(162, 221, 9, "WHITE")
    p.path("M544,80 H590 V156 H492Z", "GLASS", 6)
    p.rect(640, 66, 720, 290, "ROOF", 5, 5); p.glass(660, 88, 700, 156, 5, 5); p.rect(643, 276, 717, 288, "RED")
    for x in (630, 730): p.line(x, 180, x, 262, 5, "WHITE")
    for y in (206, 220, 234, 248): p.line(790, y, E-20, y, 3, "SHINE")                                               # lines in the steel side
    for a in (800, 1010, 1220, 1430):
        p.rect(a, 76, a+180, 176, "STEEL", 4, 6)
        for y in (94, 112, 130, 148, 162): p.line(a+12, y, a+168, y, 4)
    p.rect(1700, 76, 1960, 262, "ROOF", 4, 4); p.line(306, 292, E, 292, 5)
    p.path("M820,-6 L834,-20 H1240 L1254,-6Z", "STEEL", 6); p.rect(1420, -14, 1640, -2, "STEEL", 3, 5); p.line(1480, -14, 1580, -26, 7); p.line(1450, -28, 1540, -28, 8)
    p.bellows(E, 40, 24, 290)
    def paint(p, x):
        p.rect(x, 276, 5200, 292, "RED"); p.rect(x+130, 84, 5200, 180, "BAND")
        for y in (206, 220, 234, 248): p.line(x+10, y, 5200, y, 3, "SHINE")
    next_car(p, E+40, -4, 298, "ROOF", paint, (240, 540), 46)
    if T.FOLLOW: door(p, 2190, "ROOF", 88, 60, 290); row(p, range(2330, 5000, 200), 168, 94, 170, 12)
    return "".join(p.o)

def steel(p, x0, x1, ys):
    """Thin lines in a side of stainless steel."""
    for y in ys: p.line(x0, y, x1, y, 3.5, "SHINE")

def dome(p, x, w, y0, y1, f="ROOF", n=6):
    """A glass room on the roof. y0: its top, y1: the roof of the coach."""
    d = f"M{x},{y1} C{x+30},{y1-20} {x+60},{y0+24} {x+100},{y0+8} Q{x+116},{y0} {x+140},{y0} H{x+w-140} Q{x+w-116},{y0} {x+w-100},{y0+8} C{x+w-60},{y0+24} {x+w-30},{y1-20} {x+w},{y1}Z"
    p.path(d, "GLASS", 12); p.clip(d)
    for i in range(n): a = x+90+i*(w-160)/n; p.path(f"M{a+60:.0f},{y0} h30 l-46,{y1-y0} h-30Z", "SHINE")
    for i in range(1, n): a = x+50+i*(w-100)/n; p.rect(a-7, y0, a+7, y1, f, 0, 4)
    p.rect(x, y0, x+w, y0+14, f, 0, 5); p.unclip(); p.path(d, w=10)

def canadian():
    """The last coach of the train: steel, with a dome and a round end for the view."""
    p = Pen(); p.rail(-30, 5200); E = 2591
    p.path(f"M330,284 H{E-40} V312 H330Z", "INK"); p.box(980, 1240, 352, "panels"); p.box(1260, 1440, 346, "louvre"); p.box(1460, 1660, 352, "panels")
    p.bogie(370, 630, 48); p.bogie(1960, 2220, 48); dome(p, 610, 860, -92, 6)
    B = f"M{E},4 H330 C200,6 120,34 86,90 Q62,134 60,200 V286 Q60,300 76,300 H{E}Z"
    p.path(B, "ROOF", 12); p.clip(B); p.rect(300, 0, E+10, 40, "PALE")
    steel(p, 40, E, (52, 66, 204, 218, 232, 246, 260)); p.rect(20, 276, E+10, 310, "STEEL"); p.unclip(); p.path(B, w=9)
    p.path("M84,96 H190 V188 H64 Q66,130 84,96Z", "GLASS", 6); p.path("M126,100 h26 l-34,84 h-26Z", "SHINE")                 # the windows of the round end
    p.glass(208, 96, 336, 188, 14, 6); p.glass(354, 96, 482, 188, 14, 6); p.glass(500, 96, 628, 188, 14, 6)
    p.glass(700, 96, 790, 188, 14, 6); row(p, (840, 980, 1120, 1260), 96, 116, 188, 14); p.glass(1450, 96, 1588, 188, 14, 6)
    row(p, (1640, 1810, 1980, 2150), 138, 96, 188, 14); p.rect(2380, 52, 2474, 288, "ROOF", 5, 6); p.glass(2404, 84, 2450, 170, 6, 5)
    p.circ(100, 232, 13, "RED", 5); p.circ(100, 262, 9, "WHITE", 4); p.line(330, 40, E, 40, 5)
    p.rect(20, 292, 62, 310, "STEEL", 3, 6); p.bellows(E, 40, 40, 290)
    if T.FOLLOW:
        x = E+40; p.bogie(x+240, x+500, 48); p.path(f"M{x+40},284 H5200 V312 H{x+40}Z", "INK")
        b = f"M{x},300 V30 Q{x},4 {x+26},4 H5200 V300Z"; p.path(b, "ROOF", 12); p.clip(b); p.rect(x, 0, 5200, 40, "PALE"); steel(p, x, 5200, (52, 66, 204, 218, 232, 246, 260)); p.rect(x, 276, 5200, 310, "STEEL"); p.unclip(); p.path(b, w=9)
        row(p, range(x+190, 5000, 200), 150, 96, 188, 14); p.rect(x+50, 52, x+144, 288, "ROOF", 5, 6); p.glass(x+74, 84, x+120, 170, 6, 5)
    return "".join(p.o)

STRIPE = (("RED", 160, 168), ("WHITE", 168, 172), ("MIDNIGHT", 172, 188))
def superliner(p, x, lounge):
    """A double-deck coach. The lounge has tall windows that go up into the roof."""
    n = 2591; X = lambda v: x+v
    p.bogie(X(240), X(500), 46); p.bogie(X(n-500), X(n-240), 46); top = -109
    b = f"M{X(0)},296 V{top+56} Q{X(6)},{top+4} {X(70)},{top} H{X(n-70)} Q{X(n-6)},{top+4} {X(n)},{top+56} V296 H{X(n-640)} L{X(n-660)},344 H{X(660)} L{X(640)},296Z"
    p.path(b, "ROOF", 12); p.clip(b); p.rect(X(0), top, X(n), top+34, "PALE"); steel(p, X(0), X(n), (200, 214, 228, 242, 256))
    for f, a, c in STRIPE: p.rect(X(0), a-20, X(n), c-20, f)
    p.unclip(); p.path(b, w=10)
    if lounge:
        k = 9; q = (n-420)/k
        for i in range(k):
            a = X(210+i*q)
            p.glass(a+6, -22, a+q-6, 122, 10, 6); p.path(f"M{a+6:.0f},-34 V-66 Q{a+8:.0f},-92 {a+34:.0f},-94 H{a+q-34:.0f} Q{a+q-8:.0f},-92 {a+q-6:.0f},-66 V-34Z", "GLASS", 6)
            p.path(f"M{a+110:.0f},-90 h30 l-22,52 h-30Z", "SHINE")
    else: row(p, [X(200+i*184) for i in range(12)], 140, -20, 80, 14)
    p.rect(X(1220), 184, X(1330), 336, "ROOF", 5, 6); p.glass(X(1248), 204, X(1302), 262, 6, 5)
    row(p, [X(a) for a in (720, 880, 1040, 1400, 1560, 1720)], 118, 206, 272, 12)
    p.rect(X(n), -40, X(n+36), 130, "STEEL", 2, 6)                                                                    # people walk between the coaches on the top floor

def zephyr():
    p = Pen(); p.rail(-30, 5200); superliner(p, 40, True)
    if T.FOLLOW: p.link(2600, 2690, 274); superliner(p, 40+2627, False)
    return "".join(p.o)

def glass_dome(p, x):
    """A blue and gold coach with two floors. The top floor has a roof of glass."""
    n = 2690; X = lambda v: x+v; top = -150
    p.bogie(X(250), X(510), 48); p.bogie(X(n-510), X(n-250), 48)
    b = f"M{X(0)},296 V{top+90} Q{X(8)},{top+6} {X(110)},{top} H{X(n-110)} Q{X(n-8)},{top+6} {X(n)},{top+90} V296 H{X(n-650)} L{X(n-670)},346 H{X(670)} L{X(650)},296Z"
    p.path(b, "MIDNIGHT", 12); p.clip(b); p.rect(X(0), 112, X(n), 126, "YELLOW"); p.rect(X(0), 278, X(n), 290, "YELLOW"); p.unclip(); p.path(b, w=10)
    k = 10; q = (n-340)/k
    for i in range(k):
        a = X(170+i*q); r = a+q-12
        p.path(f"M{a:.0f},84 V{top+72} Q{a+4:.0f},{top+22} {a+44:.0f},{top+18} H{r-44:.0f} Q{r-4:.0f},{top+22} {r:.0f},{top+72} V84Z", "GLASS", 7)
        p.path(f"M{a+124:.0f},{top+24} h36 l-70,202 h-36Z", "SHINE"); p.line(a, -40, r, -40, 6)
    p.rect(X(56), 150, X(146), 292, "MIDNIGHT", 5, 6); p.glass(X(78), 170, X(124), 236, 6, 5)
    row(p, [X(a) for a in range(700, 1960, 180)], 150, 156, 246, 12)
    p.path(f"M{X(n-420)},292 V170 H{X(n-190)} V292", "BAND", 6)                                                          # the open platform for the fresh air
    for a in (n-420, n-365, n-305, n-245, n-190): p.line(X(a), 226, X(a), 290, 6, "YELLOW")
    p.line(X(n-420), 226, X(n-190), 226, 7, "YELLOW"); p.rect(X(n), 120, X(n+36), 280, "STEEL", 2, 6)

def rocky():
    p = Pen(); p.rail(-30, 5200); glass_dome(p, 40)
    if T.FOLLOW: glass_dome(p, 40+2726)
    return "".join(p.o)

# ---- India and Australia ------------------------------------------------------------------------
def darjeeling():
    """A very small blue engine with a water tank on its boiler. Drawn about two times larger, as the other narrow engines."""
    p = Pen(); p.rail(-30, 5200); f, ln = "SKY", "WHITE"; xs = (420, 700); r = 74
    p.path("M70,254 H1130 V292 H70Z", "INK", 6)
    for x in xs: wheel(p, x, r, f, 9); weight(p, x, r, f)
    smokebox(p, 176, 300, 62, 260); chimney(p, 236, 72, -66, 66)
    p.path("M300,76 H760 V250 H300Z", "INK", 8)                                                                              # boiler
    p.path("M316,214 V74 Q318,40 356,38 H700 Q738,40 740,74 V214Z", f, 9); _frame(p, 340, 66, 716, 192, ln, 5, 12)              # tank
    p.rect(470, 18, 540, 40, "INK", 5, 6); p.path("M600,38 V8 Q602,-20 630,-20 Q658,-20 660,8 V38Z", "YELLOW", 7)
    p.rect(300, 214, 760, 236, "BAND", 3, 6)
    p.path("M760,254 V70 H1000 V150 H1120 V254Z", f, 9); p.path("M786,176 V84 H976 V176Z", "INK", 6)                              # open cab
    for x in (766, 994): p.line(x, 72, x, -34, 9)
    p.path("M736,-30 Q880,-74 1024,-30 V-14 H736Z", "INK", 6); _frame(p, 784, 192, 1096, 240, ln, 4)
    coal(p, 1004, 1120, 152, 40)
    p.path("M70,254 V196 H176 V254Z", f, 8); p.path("M84,196 L104,172 H150 L166,196Z", "INK", 5)                                   # the box with sand in front
    p.rect(170, 270, 306, 338, f, 8, 7); p.line(184, 288, 292, 288, 3, ln); rod(p, 306, 304, 420, 304, 6); rod(p, 400, 304, 700, 330, 9)
    coupling(p, xs, r, 11); p.circ(128, 148, 19, "YELLOW", 6); p.circ(128, 148, 8, "WHITE")
    p.rect(44, 256, 74, 300, "RED", 3, 6); p.rect(18, 270, 44, 286, "STEEL", 3, 5); ng_rear(p, 1130, 282)
    if T.FOLLOW: narrow_coach(p, 1190, "SKY", "WHITE", "ROOF", 1080, 30)
    return "".join(p.o)

def ghan():
    """A large red engine, then coaches of stainless steel."""
    p = Pen(); p.rail(); E = 2200
    def six(m, h):
        for x in (m-h, m, m+h): p.circ(x, 333, 51, "INK"); p.circ(x, 333, 38, "STEEL"); p.circ(x, 333, 31, "INK")
        p.path(f"M{m-h-66},286 H{m+h+66} V314 H{m+h+28} L{m+h+14},326 H{m-h-14} L{m-h-28},314 H{m-h-66}Z", "STEEL", 6)
        for x in (m-h, m, m+h): p.path(f"M{x-21},308 H{x+21} L{x+17},346 Q{x},357 {x-17},346Z", "STEEL", 5); p.circ(x, 332, 9, "SHINE", 4)
    six(440, 186); six(1760, 186); p.path("M800,284 H1400 V330 L1372,354 H828 L800,330Z", "STEEL", 7); p.line(806, 306, 1394, 306, 4)
    p.path("M56,268 H2150 V296 H200 L170,340 H72 L56,310Z", "BAND", 7)
    B = "M56,272 V176 Q58,158 76,150 L122,136 L158,34 Q166,12 192,8 L560,-6 H2070 Q2110,-4 2124,30 V272Z"
    p.path(B, "RED", 12); p.clip(B); p.rect(180, -10, 2140, 36, "STEEL"); p.unclip(); p.path(B, w=9)
    p.path("M128,134 L160,40 Q164,30 176,30 H206 L176,134Z", "INK", 5); p.path("M146,124 L174,46 H188 L162,124Z", "SHINE")
    p.line(76, 152, 184, 134, 5); p.rect(66, 180, 96, 214, "INK", 5, 4); p.circ(81, 190, 7, "WHITE"); p.circ(81, 204, 7, "WHITE")
    p.glass(228, 56, 316, 134, 6, 6); p.rect(350, 50, 424, 262, "RED", 4, 5); p.glass(366, 68, 408, 134, 4, 5)
    for x in (340, 436): p.line(x, 150, x, 256, 5, "WHITE")
    for a in range(520, 1300, 170): p.rect(a, 60, a+154, 220, "RED", 3, 4); p.rect(a+14, 76, a+60, 100, "STEEL", 2, 3)
    p.rect(1380, 54, 1560, 220, "STEEL", 4, 6)
    for y in range(72, 214, 16): p.line(1394, y, 1546, y, 4)
    p.path("M1620,40 L1640,-20 H2030 L2050,40 V150 H1620Z", "STEEL", 7)
    for y in range(-2, 146, 17): p.line(1640, y, 2032, y, 4)
    p.rect(900, -18, 1120, 0, "STEEL", 4, 6); p.rect(2150, 276, 2196, 294, "STEEL", 2, 5)
    if T.FOLLOW:
        for x in (E+10, E+10+2340):
            p.link(x-60, x+30, 286)
            p.bogie(x+230, x+490, 46); p.path(f"M{x+20},284 H{x+2280} V310 H{x+20}Z", "INK"); b = f"M{x},294 V44 Q{x+4},10 {x+50},6 H{x+2250} Q{x+2296},10 {x+2300},44 V294Z"
            p.path(b, "ROOF", 12); p.clip(b); p.rect(x, 0, x+2300, 40, "PALE"); steel(p, x, x+2300, (54, 68, 200, 214, 228, 242, 256, 270)); p.unclip(); p.path(b, w=9)
            p.rect(x+40, 54, x+128, 284, "ROOF", 5, 6); p.glass(x+62, 86, x+106, 170, 6, 5); row(p, range(x+190, x+2100, 190), 146, 92, 180, 12)
    return "".join(p.o)

# ---- a funicular and a hanging monorail ---------------------------------------------------------
def funicular():
    """The cliff railway at Lynton: a level car on a frame like a wedge, with a water tank, on a steep track."""
    p = Pen(); rise = lambda x: 384-(x-40)*.18
    p.path(f"M40,384 L1200,{rise(1200):.0f} V384Z", "STEEL", 6)                                    # the cliff
    for x in range(120, 1180, 90): p.line(x, rise(x), x+26, rise(x+26), 14)
    p.path("M110,170 H1130 L110,330Z", "ROOF", 9)                                                   # the frame
    p.path("M170,184 H600 L170,262Z", "BLUE", 7)                                                    # the water tank
    for x in (230, 860):
        y = rise(x)-36; p.circ(x, y, 36, "INK"); p.circ(x, y, 22, "STEEL"); p.circ(x, y, 8, "INK")
    p.rect(120, 148, 1140, 176, "INK", 4)
    p.rect(200, -6, 1060, 148, "FOREST", 16, 10); p.rect(200, 84, 1060, 148, "YELLOW", 4, 6)
    for x in range(240, 1000, 134): p.glass(x, 12, x+108, 78, 10, 6)
    p.path("M176,4 Q190,-34 240,-38 H1020 Q1070,-34 1084,4Z", "PALE", 8)
    for x in (130, 1100):                                                                           # the open ends
        p.line(x, 148, x, 66, 9); p.line(x+30, 148, x+30, 66, 6)
    p.line(130, 66, 200, 66, 9); p.line(1060, 66, 1130, 66, 9)
    return "".join(p.o)

def schwebebahn():
    """The hanging railway of Wuppertal: the wheels are on top of the rail and the car hangs below."""
    p = Pen()
    p.path("M0,384 V356 Q60,340 120,356 T240,356 T360,356 T480,356 T600,356 T720,356 T840,356 T960,356 T1080,356 T1200,356 T1320,356 T1440,356 V384Z", "BLUE", 5)
    for x in (26, 1394):
        p.path(f"M{x},10 H{x+40} L{x+70},360 H{x+30} L{x+20},60 L{x+10},360 H{x-30}Z", "GREEN", 8)
    p.rect(0, -12, 1460, 18, "GREEN", 4, 8)
    for x in range(40, 1420, 70): p.line(x, -10, x+35, 16, 5); p.line(x+35, 16, x+70, -10, 5)
    for x in (330, 1100):
        for a in (x-44, x+44): p.circ(a, -34, 24, "INK"); p.circ(a, -34, 9, "STEEL")
        p.path(f"M{x-70},-34 H{x+70} L{x+30},-6 V70 H{x-30} V-6Z", "STEEL", 8)
    p.path("M150,68 H1280 Q1330,74 1336,130 V262 Q1332,296 1290,298 H140 Q98,296 94,262 V130 Q100,74 150,68Z", "PALE", 11)
    p.rect(100, 232, 1330, 270, "BLUE", 4)
    p.path("M110,108 H190 V196 H104 V128Z", "GLASS", 7); p.path("M1240,108 H1318 L1326,140 V196 H1240Z", "GLASS", 7)
    for x in (220, 560, 900):
        p.rect(x, 96, x+110, 290, "BLUE", 6, 7); p.glass(x+14, 110, x+50, 196, 6, 5); p.glass(x+60, 110, x+96, 196, 6, 5)
        for a in (x+136, x+236): 
            if a < 1200: p.glass(a, 108, a+80, 196, 10, 6)
    p.rect(150, 58, 1280, 72, "ROOF", 6, 6)
    return "".join(p.o)

def siklo():
    """The Castle Hill funicular of Budapest: a wooden car made of three boxes, set like three steps."""
    p = Pen(); rise = lambda x: 384-(x-40)*.3
    p.path(f"M40,384 L1100,{rise(1100):.0f} V384Z", "STEEL", 6)
    for x in range(120, 1080, 90): p.line(x, rise(x), x+26, rise(x+26), 14)
    for x in (260, 800):
        y = rise(x)-32; p.circ(x, y, 32, "INK"); p.circ(x, y, 19, "STEEL"); p.circ(x, y, 7, "INK")
    p.path(f"M120,{rise(120)-44:.0f} L1020,{rise(1020)-44:.0f} V{rise(1020)-74:.0f} H750 V{rise(750)-74:.0f} H480 V{rise(480)-74:.0f} H180Z", "INK", 6)
    for x in (180, 470, 760):
        top = rise(x+135)-278; floor = rise(x+135)-56
        p.rect(x, top, x+270, floor, "YELLOW", 10, 10)
        p.rect(x+4, floor-78, x+266, floor-4, "RED", 6, 6)
        for a in (x+20, x+106, x+192): p.glass(a, top+28, a+60, floor-96, 8, 6)
        p.path(f"M{x-10},{top+6} Q{x+10},{top-30} {x+60},{top-32} H{x+210} Q{x+260},{top-30} {x+280},{top+6}Z", "RED", 8)
    return "".join(p.o)

def disney_monorail():
    """The monorail of Walt Disney World: a long white train that sits astride a concrete beam."""
    p = Pen()
    for x in (250, 1150):
        p.path(f"M{x-34},312 H{x+34} L{x+22},384 H{x-22}Z", "STEEL", 6)
    p.rect(0, 268, 1460, 316, "ROOF", 8, 8)
    p.path("M40,296 V190 Q42,96 190,82 H1270 Q1418,96 1420,190 V296 H1290 V268 H170 V296Z", "PALE", 11)
    p.rect(46, 214, 1414, 244, "RED", 3)
    p.path("M58,186 Q66,108 176,100 V186Z", "GLASS", 7); p.path("M1402,186 Q1394,108 1284,100 V186Z", "GLASS", 7)
    for x in (206, 418, 630, 842, 1054):
        p.line(x-8, 84, x-8, 268, 7)
        p.glass(x+6, 112, x+62, 188, 12, 5); p.glass(x+132, 112, x+192, 188, 12, 5)
        p.rect(x+72, 108, x+122, 262, "ROOF", 8, 6); p.glass(x+80, 118, x+114, 186, 6, 4)
    p.line(1262, 84, 1262, 268, 7)
    return "".join(p.o)

def great_orme():
    """The Great Orme Tramway of Llandudno: a long blue cable car with open sides and a platform at each end."""
    p = Pen(); p.rail(20, 1180)
    for a, b in ((250, 360), (820, 930)):
        p.path(f"M{a-46},322 H{b+46} L{b+26},352 H{a-26}Z", "STEEL", 6)
        for x in (a, b): p.circ(x, 350, 33, "INK"); p.circ(x, 350, 21, "STEEL"); p.circ(x, 350, 8, "INK")
    p.rect(52, 292, 1128, 322, "MIDNIGHT", 5, 8)
    for x0, x1 in ((48, 150), (1030, 1132)): p.rect(x0, 342, x1, 356, "YELLOW", 4, 5)
    for x in (58, 140, 1040, 1122): p.line(x, 292, x, 60, 9)                              # posts of the platforms
    for x0, x1 in ((48, 230), (950, 1132)):                                             # the end panels
        p.rect(x0, 184, x1, 300, "NAVY", 10, 9); p.rect(x0+18, 200, x1-18, 284, "IVORY", 14); p.rect(x0+30, 210, x1-30, 274, "NAVY", 10)
    p.text(139, 264, "6", 66, "IVORY"); p.text(1041, 264, "6", 66, "IVORY")
    p.rect(230, 70, 950, 186, "PALE", 0, 8)                                              # the open side
    for i in range(6):
        x = 236+i*120
        p.glass(x+10, 84, x+102, 182, 26, 6)
        if i != 2:                                                                       # people on the seats
            c = x+(40 if i % 2 else 70); p.path(f"M{c-30},182 Q{c-28},140 {c},138 Q{c+28},140 {c+30},182Z", ("RED", "GREEN", "BLUE")[i % 3], 4)
            p.circ(c, 122, 19, "ORANGE", 4)
    p.rect(220, 182, 960, 306, "NAVY", 6, 10); p.rect(244, 200, 936, 286, "IVORY", 16); p.rect(256, 210, 924, 276, "NAVY", 12)
    for x in (340, 840): p.path(f"M{x-34},243 L{x},224 L{x+34},243 L{x},262Z", "IVORY")
    p.line(430, 243, 750, 243, 10, "IVORY")
    p.path("M16,72 Q30,18 150,12 H1030 Q1150,18 1164,72Z", "IVORY", 10); p.rect(150, -4, 1030, 16, "ROOF", 8, 7)
    p.line(470, -4, 150, -48, 11); p.circ(146, -48, 13, "STEEL", 5); p.line(470, -4, 520, -4, 14)   # the pole for the wire
    return "".join(p.o)

# folder: (function, title, background ink, title ink, portrait (scale, x), landscape (scale, x), cut-out x0, x1)
P = (1.28, 62)
DOME = 342                       # the Train Fact box cuts off higher parts, and the glass roof must be visible
TRAINS = {
    "shinkansen-0":       (shinkansen_0, "Tokyo", "RED", "WHITE", P, (1.06, 88), 0, 2560),
    "shinkansen-n700s":   (shinkansen_n700s, "Kyoto", "ROSE", "WHITE", (0.98, 62), (0.98, 88), 0, 2776),
    "shinkansen-e5":      (shinkansen_e5, "Hayabusa", "PASTEL", "INK", (0.72, 62), (0.98, 88), 0, 2691),
    "doctor-yellow":      (doctor_yellow, "Dr Yellow", "BLUE", "YELLOW", (1.04, 62), (0.98, 88), 0, 2776),
    "tgv-sud-est":        (tgv, "Lyon", "IVORY", "INK", (1.34, 62), (1.10, 88), 0, 2250),
    "ice3":               (ice3, "Cologne", "GREEN", "WHITE", (1.28, 62), (1.04, 88), 0, 2620),
    "frecciarossa-1000":  (frecciarossa, "Milan", "CREAM", "INK", (1.24, 62), (1.06, 88), 0, 2547),
    "glacier-express":    (glacier_express, "Zermatt", "PASTEL", "INK", (0.98, 62), (0.72, 88), 0, 1480),
    "bernina-express":    (bernina_express, "Bernina", "YELLOW", "INK", (1.24, 62), (0.74, 88), 0, 1682),
    "gornergrat-polaris": (gornergrat, "Matterhorn", "MIDNIGHT", "WHITE", (1.30, 62), (0.92, 88), 0, 1741),
    "jungfrau":           (jungfrau, "Jungfrau", "CREAM", "INK", (1.28, 62), (0.98, 88), 0, 1601),
    "orient-express":     (orient_express, "Orient Express", "ORANGE", "INK", (1.28, 62), (0.76, 70), 10, 2420),
    "shanghai-maglev":    (maglev, "Shanghai", "RED", "WHITE", (1.20, 62), (1.00, 88), 0, 2737),
    "acela":              (acela, "Boston", "GREEN", "WHITE", (1.28, 62), (1.06, 88), 0, 2163),
    "canadian":           cut(canadian, -100, "Canada", "RED", "WHITE", (0.98, 62), (0.98, 88), 0, 2632, DOME),
    "california-zephyr":  cut(zephyr, -118, "Zephyr", "BLUE", "WHITE", (1.16, 62), (0.98, 88), 20, 2668, DOME),
    "rocky-mountaineer":  cut(rocky, -158, "Rockies", "PASTEL", "INK", (1.16, 62), (0.98, 88), 20, 2768, DOME),
    "darjeeling":         cut(darjeeling, -74, "Darjeeling", "IVORY", "INK", (1.20, 72), (0.96, 88), 10, 1174),
    "lynton-cliff-railway": (funicular, "Lynton", "IVORY", "INK", (1.20, 72), (0.96, 88), 0, 1210),
    "great-orme-tramway": (great_orme, "Llandudno", "IVORY", "INK", (1.20, 68), (0.98, 88), 0, 1185),
    "budapest-funicular": (siklo, "Budapest", "CREAM", "INK", (1.20, 70), (0.98, 88), 0, 1110),
    "disney-monorail":    (disney_monorail, "Florida", "SKY", "INK", (1.20, 62), (0.98, 88), 0, 1480),
    "wuppertal-monorail": (schwebebahn, "Wuppertal", "CREAM", "INK", (1.20, 62), (0.98, 88), 0, 1480),
    "the-ghan":           (ghan, "The Ghan", "IVORY", "INK", (1.28, 62), (0.74, 88), 0, 2202),
}
TOYS = {}                        # these trains are never in the departure list, so they have no toy train
# strip.svg changes orange to yellow and grey to white, to be clear at a small size. For these trains that is the wrong
# colour, so they have no strip.svg: the Train Fact box then uses the drawing of portrait.svg.
TRUE_COLOURS = ("tgv-sud-est", "gornergrat-polaris", "acela", "canadian", "california-zephyr")
STRIPS = tuple(t for t in TRAINS if t not in TRUE_COLOURS)
