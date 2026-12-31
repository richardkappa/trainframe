"""More trains: London lines, other main lines, and steam locomotives. Same rules as trains.py.

Each function returns SVG shapes for one train that faces left. rail() is always the first shape.
"""
import math
import trains as T
from trainart import Pen, C

def _slab(p, body, f): p.path(body, f, 12); p.clip(body)
def _end(p, body): p.unclip(); p.path(body, w=9)
def _curve(p, d, ink, w): p.o.append(f'<path d="{d}" fill="none" stroke="{C[ink]}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')
def _frame(p, x0, y0, x1, y1, ink, w=4, r=8):
    p.o.append(f'<rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" rx="{r}" fill="none" stroke="{C[ink]}" stroke-width="{w}"/>')
def _panto(p, x, y=10):
    p.rect(x-60, y-14, x+110, y, "STEEL", 3, 6); p.line(x, y-14, x+88, y-32, 7); p.line(x+88, y-32, x+10, y-52, 7); p.line(x-34, y-52, x+54, y-52, 9)

# ---- London ---------------------------------------------------------------------
def _tram_wheels(p, *xs):
    for a in xs: p.circ(a, 351, 33, "INK"); p.circ(a, 351, 20, "STEEL"); p.circ(a, 351, 8, "SHINE")
def _fold(p, x, w):
    """The rubber fold between two parts of a tram, from the roof to the floor."""
    p.rect(x-3, 50, x+w+3, 330, "STEEL", 3, 6)
    for q in (x+w/3, x+w*2/3): p.line(q, 55, q, 325, 3)
def _mirrored(p, middle, draw):
    """The same shapes again, turned round: the other end of a tram."""
    p.o.append(f'<g transform="translate({2*middle},0) scale(-1,1)">'); draw(); p.o.append('</g>')

TRAM = "M1390,34 H150 C120,34 104,42 98,62 L62,214 Q56,238 56,262 V316 Q56,342 82,342 H1390Z"
TRAM_MIDDLE = 1460
def tram():
    """CR4000: two long parts, and between them a very short part that stands on the middle wheels. One pantograph."""
    p = Pen(); p.rail()
    def end():
        _tram_wheels(p, 290, 470); _slab(p, TRAM, "WHITE")
        p.rect(40, 20, 1400, 78, "LEAF"); p.rect(236, 88, 1400, 214, "BAND"); p.rect(200, 284, 1400, 350, "BLUE")
        p.path("M30,20 H236 V350 H30Z", "LEAF")
        p.path("M30,70 H170 L140,222 H30Z", "INK"); p.path("M106,82 H156 L130,210 H76Z", "GLASS"); p.path("M126,82 h16 l-28,128 h-16Z", "SHINE")
        p.path("M30,232 H150 V270 H30Z", "WHITE"); p.path("M30,316 H200 V350 H30Z", "NAVY")
        _end(p, TRAM)
        p.circ(88, 252, 9, "YELLOW", 4); p.circ(114, 252, 9, "WHITE", 4)
        p.line(236, 80, 236, 338, 5); p.line(236, 80, 1390, 80, 4)
        p.glass(180, 92, 224, 206, 6, 6)
        for a, b in ((252, 400), (600, 740), (752, 892), (1100, 1234), (1246, 1380)): p.glass(a, 98, b, 204, 6)
        for x in (420, 920):
            p.rect(x, 82, x+160, 334, "WHITE", 0, 6)
            for a in (x+10, x+84): p.glass(a, 96, a+66, 270, 6, 5)
            p.line(x+80, 84, x+80, 332, 6); p.button(x+168 if x < 500 else x+164, 226)
        p.path("M560,34 L572,14 H820 L832,34Z", "STEEL", 6)
    m = TRAM_MIDDLE; _tram_wheels(p, m-95, *([m+95] if T.FOLLOW else [])); end(); _panto(p, 1000, 34)
    if T.FOLLOW: _mirrored(p, m, end); _fold(p, 1496, 34)
    _fold(p, 1390, 34)
    p.rect(1424, 34, 1496, 342, "WHITE", 0, 9); p.rect(1429, 39, 1491, 78, "LEAF"); p.rect(1429, 88, 1491, 214, "BAND"); p.rect(1429, 284, 1491, 337, "BLUE"); p.glass(1438, 98, 1482, 204, 6)
    return "".join(p.o)

VARIO = "M640,34 H262 C206,35 170,48 146,78 L78,214 Q56,252 54,284 V318 Q56,342 84,342 H640Z"
VARIO_MIDDLE = 1635
def variobahn():
    """Stadler Variobahn: five parts. The two ends and the short part in the middle have wheels; the two long parts hang between them."""
    p = Pen(); p.rail()
    def door(x, wd=150):
        p.rect(x, 82, x+wd, 334, "WHITE", 0, 6); h = wd/2
        for a in (x+9, x+h+4): p.glass(a, 96, a+h-13, 276, 8, 5)
        p.line(x+h, 84, x+h, 332, 6)
    def part(x0, x1):
        d = f"M{x0},34 H{x1} V342 H{x0}Z"; _slab(p, d, "WHITE"); p.rect(x0-9, 20, x1+9, 74, "LEAF"); p.rect(x0-9, 84, x1+9, 222, "BAND"); p.rect(x0-9, 290, x1+9, 350, "BLUE"); _end(p, d); p.line(x0, 78, x1, 78, 4)
    def end():
        _tram_wheels(p, 400, 560); _slab(p, VARIO, "WHITE")
        p.rect(300, 20, 650, 74, "LEAF"); p.rect(300, 84, 650, 222, "BAND"); p.rect(280, 290, 650, 350, "BLUE")
        p.path("M30,20 H330 C300,120 300,230 340,350 H30Z", "LEAF")
        p.path("M30,40 H220 C176,70 150,150 112,232 H30Z", "INK"); p.path("M150,86 L188,64 C164,100 138,160 112,214 L92,214Z", "GLASS")
        p.path("M170,82 l14,-10 c-22,40 -40,84 -62,134 h-14Z", "SHINE")
        p.path("M30,300 H262 L280,350 H30Z", "BLUE")
        _end(p, VARIO)
        p.path("M72,246 L112,238 L122,250 L104,268 L66,270Z", "INK", 4); p.circ(92, 255, 7, "WHITE")
        p.line(340, 78, 640, 78, 4); door(206, 128); p.glass(366, 94, 490, 212, 8); p.glass(504, 94, 626, 212, 8)
        p.path("M330,34 L342,14 H590 L602,34Z", "STEEL", 6)
        part(700, 1420); door(900); p.button(1060, 226)                                          # a long part with no wheels
        for a, b in ((716, 884), (1086, 1240), (1254, 1406)): p.glass(a, 94, b, 212, 8)
        p.path("M860,34 L872,14 H1240 L1252,34Z", "STEEL", 6)
        _fold(p, 640, 60); _fold(p, 1420, 70)
    m = VARIO_MIDDLE; end()
    if T.FOLLOW:
        _mirrored(p, m, end); _tram_wheels(p, m-85, m+85); part(1490, 1780)
        for a in (1506, 1642): p.glass(a, 94, a+122, 212, 8)
        _panto(p, m-20, 34)
    return "".join(p.o)

# New Routemaster, side with the doors. 0.9 of the scale of the trains, so that the two decks fit.
BUS = "M1020,340 V52 C1018,16 1000,2 966,0 H118 C78,2 62,18 58,52 L44,300 Q42,340 58,340Z"
def routemaster():
    p = Pen(); p.rail()
    _slab(p, BUS, "RED")
    p.rect(30, -5, 1040, 14, "ROSE")
    p.path("M30,40 H930 C960,44 968,60 962,84 C950,140 930,150 900,150 H30Z", "BAND")                # upper windows
    p.path("M30,196 H640 C720,196 770,150 800,120 H930 C880,180 830,304 720,304 H620 L600,286 H30Z", "BAND")   # lower windows and the stairs at the rear
    p.path("M30,20 H120 L96,330 H30Z", "INK")
    _end(p, BUS)
    p.path("M66,50 H108 L102,144 H58Z", "GLASS"); p.path("M54,196 H98 L92,290 H48Z", "GLASS")
    p.rect(60, 158, 98, 182, "INK", 3); p.rect(66, 165, 92, 174, "YELLOW")
    for a, b in ((130, 262), (274, 406), (418, 550), (562, 694), (706, 816)): p.glass(a, 50, b, 140, 8)
    p.path("M828,50 H926 C948,54 950,66 946,84 C938,124 922,140 896,140 H828Z", "GLASS")
    p.path("M806,132 H904 C872,196 830,292 716,292 H690 C760,250 786,180 806,132Z", "GLASS"); p.path("M836,150 h26 c-24,52 -52,96 -92,120 h-30 c44,-28 74,-72 96,-120Z", "SHINE")
    for a, b in ((336, 440), (562, 664)): p.glass(a, 206, b, 276, 8)
    p.circ(66, 312, 8, "WHITE", 4)
    for x, w in ((108, 92), (450, 104), (900, 96)):                                                 # three doors
        p.rect(x, 178, x+w, 334, "RED", 4, 6)
        for a in (x+9, x+w/2+4): p.glass(a, 190, a+w/2-13, 320, 5, 5)
        p.line(x+w/2, 180, x+w/2, 332, 5)
    p.rect(1010, 262, 1022, 300, "ORANGE", 2, 3)
    for a in (268, 800):
        p.path(f"M{a-62},344 V326 C{a-56},276 {a+56},276 {a+62},326 V344Z", "INK")
        p.circ(a, 336, 46, "INK"); p.circ(a, 336, 27, "SHINE"); p.circ(a, 336, 10, "STEEL", 4)
        for i in range(6): t = i*math.pi/3; p.circ(a+18*math.cos(t), 336+18*math.sin(t), 2.8, "INK")
    p.line(330, 322, 440, 322, 4); p.line(570, 322, 730, 322, 4)
    return "".join(p.o)

DLR = "M1760,24 H170 C128,24 104,36 94,62 L66,200 Q58,240 60,282 Q62,318 92,318 H190 L212,296 H1760Z"
def dlr():
    p = Pen(); p.rail(); p.path("M200,278 H1760 V304 H200Z", "INK")
    p.box(640, 820, 346, "panels"); p.box(836, 1000, 350, "louvre"); p.box(1016, 1180, 346, "panels")
    p.bogie(290, 480, 40); p.bogie(1370, 1560, 40); p.coupler()
    _slab(p, DLR, "WHITE")
    p.rect(236, 178, 1770, 300, "LEAF"); p.rect(236, 74, 1770, 178, "BAND")
    p.path("M30,40 H140 C124,60 118,80 112,110 L86,250 Q84,276 92,300 H30Z", "INK")
    _end(p, DLR)
    p.path("M106,72 L124,72 L98,206 H80Z", "GLASS"); p.circ(82, 246, 10, "WHITE", 4)
    p.line(236, 74, 1760, 74, 4); p.line(236, 74, 236, 290, 4); p.line(212, 288, 1760, 288, 6)
    for a, b in ((250, 372), (384, 506), (740, 900), (912, 1072), (1306, 1440), (1452, 1586), (1598, 1740)): p.glass(a, 84, b, 168, 8)
    p.display(384, 84, 506, 168)
    for x in (540, 1106):
        p.rect(x, 66, x+168, 286, "WHITE", 0, 6)
        for a in (x+18, x+94): p.glass(a, 84, a+56, 206, 10, 6)
        p.line(x+84, 68, x+84, 284, 6); p.button(x+178, 190)
    p.path("M520,20 L532,4 H1200 L1212,20Z", "ROOF", 6)
    p.bellows(1760, 44, 40, 290)
    if T.FOLLOW:
        p.rect(1804, 24, 2700, 296, "WHITE", 0, 9); p.rect(1809, 74, 2700, 178, "BAND"); p.rect(1809, 178, 2700, 291, "LEAF")
        for a in range(1824, 2600, 150): p.glass(a, 84, a+136, 168, 8)
    return "".join(p.o)

C345 = "M2362,8 H260 C196,9 156,26 132,60 L82,196 Q62,250 60,296 V320 Q62,338 84,340 H210 L236,292 H2362Z"
def class345():
    p = Pen(); p.rail(); p.path("M228,276 H2362 V304 H228Z", "INK")
    p.box(640, 800, 350, "louvre"); p.box(816, 1080, 346, "panels"); p.box(1096, 1220, 354, "fan"); p.box(1236, 1480, 346, "panels"); p.box(1496, 1660, 350, "louvre")
    p.bogie(320, 560); p.bogie(1860, 2100)
    _slab(p, C345, "WHITE")
    p.rect(300, 0, 2370, 40, "ROOF"); p.path("M150,40 H2370 V47 H150Z", "ORANGE")
    p.path("M372,92 H2370 V196 H372Z", "INK"); p.path("M372,196 H2370 V232 H372Z", "PASTEL"); p.path("M330,232 H2370 V280 H330Z", "BLUE")
    p.path("M20,-4 H250 C214,18 196,34 184,58 L132,206 L20,216Z", "INK")
    p.path("M20,264 H234 V350 H20Z", "BAND")
    _end(p, C345)
    p.path("M150,66 Q160,46 182,34 L200,36 Q180,56 172,76 L130,190 H102Z", "GLASS"); p.path("M166,60 l18,-14 l-54,140 h-16Z", "SHINE")
    p.circ(112, 236, 11, "WHITE", 5); p.line(64, 264, 232, 264, 4)
    p.path("M226,96 Q232,84 246,84 H280 V160 Q230,176 206,158Z", "INK", 5); p.path("M246,96 h16 l-18,58 h-16Z", "GLASS")
    p.rect(306, 66, 372, 272, "WHITE", 6, 5); p.glass(324, 84, 354, 160, 8, 5); p.rect(318, 188, 324, 208, "INK", 2)
    for a, b in ((384, 450), (640, 770), (780, 910), (920, 1040), (1230, 1360), (1370, 1500), (1510, 1640), (1836, 1966), (1976, 2106), (2116, 2230), (2240, 2350)): p.glass(a, 102, b, 186, 8)
    p.display(780, 102, 910, 186)
    for x in (462, 1054, 1654):
        p.rect(x, 62, x+166, 278, "WHITE", 0, 6)
        for a in (x+20, x+104): p.glass(a, 84, a+42, 200, 20, 6)
        p.line(x+83, 64, x+83, 276, 7); p.line(x+83, 90, x+83, 262, 3, "YELLOW"); p.button(x+176, 122)
    p.line(236, 284, 2362, 284, 6)
    for x in (620, 1300, 1900): p.path(f"M{x},4 L{x+10},-10 H{x+260} L{x+270},4Z", "STEEL", 6)
    p.bellows(2362, 46, 26, 288)
    if T.FOLLOW:
        p.rect(2408, 8, 3300, 292, "WHITE", 0, 9); p.rect(2413, 92, 3300, 196, "INK"); p.rect(2413, 196, 3300, 232, "PASTEL"); p.rect(2413, 232, 3300, 287, "BLUE")
        for a in range(2430, 3200, 150): p.glass(a, 102, a+134, 186, 8)
    return "".join(p.o)

TUBE = "M1610,96 H150 C112,96 92,108 86,136 L70,250 V322 H1610Z"
def tube1972():
    p = Pen(); p.rail(); p.path("M80,306 H1610 V334 H80Z", "INK")
    p.box(560, 700, 356, "louvre", 318); p.box(716, 900, 354, "panels", 318); p.box(916, 1080, 356, "louvre", 318)
    for a, b in ((230, 420), (1250, 1440)):
        for x in (a, b): p.circ(x, 345, 39, "INK"); p.circ(x, 345, 27, "STEEL"); p.circ(x, 345, 10, "SHINE", 4)
        p.path(f"M{a-40},318 H{b+40} L{b+20},342 H{a-20}Z", "STEEL", 6)
    p.rect(30, 322, 74, 344, "STEEL", 4, 6)
    _slab(p, TUBE, "WHITE")
    p.rect(60, 80, 1620, 142, "ROOF"); p.rect(190, 278, 1620, 330, "BLUE")
    p.path("M40,80 H190 V330 H40Z", "RED"); p.path("M40,80 H170 V122 H40Z", "BAND")
    _end(p, TUBE)
    p.path("M78,146 H112 V222 H70Z", "INK", 4); p.circ(84, 256, 9, "YELLOW", 4); p.line(190, 100, 190, 318, 5)
    p.path("M132,152 H174 V226 H128Z", "GLASS", 6)
    p.line(190, 142, 1610, 142, 4)
    def leaf(x, w):
        p.rect(x, 128, x+w, 316, "RED", 0, 6); p.glass(x+w/2-24, 150, x+w/2+24, 236, 8, 6)
    leaf(206, 78)
    for x in (508, 1010): leaf(x, 80); leaf(x+80, 80)
    leaf(1490, 78)
    for a, b in ((304, 390), (404, 490), (688, 834), (848, 994), (1190, 1330), (1344, 1470)): p.glass(a, 156, b, 238, 10, 6)
    p.line(76, 318, 1610, 318, 6)
    p.rect(1610, 180, 1650, 312, "STEEL", 0, 6)
    if T.FOLLOW:
        b = "M1650,322 V136 Q1654,98 1690,96 H2700 V322Z"; p.path(b, "WHITE", 9); p.rect(1692, 101, 2700, 142, "ROOF"); p.rect(1655, 278, 2700, 317, "BLUE")
        leaf(1670, 78); leaf(1980, 80); leaf(2060, 80)
        for a in (1766, 1866, 2160, 2310, 2460): p.glass(a, 156, a+88, 238, 10, 6)
    return "".join(p.o)

C701 = "M2010,14 H250 C196,15 160,28 138,56 C100,116 72,196 58,262 L56,300 Q56,312 68,314 L176,336 L200,290 H2010Z"
def class701():
    p = Pen(); p.rail(); p.path("M196,274 H2010 V302 H196Z", "INK")
    p.box(630, 830, 350, "panels"); p.box(850, 1060, 334, "louvre"); p.box(1130, 1210, 344); p.box(1226, 1340, 354, "vent"); p.box(1356, 1470, 346, "louvre")
    p.bogie(290, 495); p.bogie(1617, 1822); p.coupler()
    _slab(p, C701, "WHITE")
    p.path("M20,58 H1366 V200 L1216,300 H210 V350 H20Z", "MIDNIGHT"); p.rect(1216, 262, 2020, 300, "MIDNIGHT")
    p.path("M20,0 H240 C186,26 170,40 156,62 C120,120 92,200 78,262 L20,262Z", "INK")
    _end(p, C701)
    _curve(p, "M232,22 C186,34 168,48 154,70 C122,128 96,204 82,266", "YELLOW", 9)
    p.path("M126,118 L150,82 L166,82 V150 H110Z", "GLASS", 5); p.line(206, 58, 2010, 58, 4)
    p.rect(196, 66, 262, 270, "MIDNIGHT", 6, 5); p.glass(214, 84, 244, 156, 6, 5); p.circ(150, 224, 9, "MIDNIGHT", 4)
    for a, b in ((372, 508), (908, 1044), (1062, 1198), (1216, 1352), (1612, 1748), (1766, 1902)): p.glass(a, 88, b, 184, 14, 6)
    p.display(752, 88, 890, 184); p.path("M752,88 H890 V184 H752Z", w=6)
    for x, f in ((545, "WHITE"), (1404, "MIDNIGHT")):
        p.rect(x, 62, x+162, 278, f, 0, 6)
        for a in (x+22, x+98): p.glass(a, 84, a+42, 194, 18, 6)
        p.line(x+81, 64, x+81, 276, 7); p.button(x+172, 126)
    p.line(200, 283, 2010, 283, 6)
    p.path("M320,10 L330,-4 H500 L510,10Z", "STEEL", 6); p.path("M830,10 L840,-4 H1270 L1280,10Z", "STEEL", 6)
    p.bellows(2010, 44, 30, 286)
    if T.FOLLOW:
        p.rect(2054, 14, 2900, 290, "WHITE", 0, 9); p.rect(2059, 262, 2900, 285, "MIDNIGHT")
        for a in (2120, 2274): p.glass(a, 88, a+136, 184, 14, 6)
        p.rect(2460, 62, 2622, 278, "MIDNIGHT", 0, 6)
    return "".join(p.o)

# ---- Hitachi trains: GWR and LNER --------------------------------------------------
def _hitachi(kind):
    p = Pen(); B = T.CAB805; gwr = kind == "gwr"
    p.rail(); p.path("M246,282 H2600 V306 H246Z", "INK")
    p.box(760, 940, 350, "panels"); p.box(956, 1250, 354, "louvre"); p.box(1266, 1380, 354, "fan"); p.box(1396, 1640, 350, "panels"); p.box(1656, 1830, 342, "vent")
    p.bogie(390, 650); p.bogie(2020, 2280)
    _slab(p, B, "FOREST" if gwr else "WHITE")
    if gwr:
        p.rect(500, 0, 2610, 30, "GREEN"); p.path("M20,262 H2610 V274 H20Z", "ROOF")
    else:
        p.rect(540, 88, 2610, 196, "RED")                                   # red band that comes from the nose
        p.path("M20,300 V190 L196,190 L336,76 C420,60 480,70 560,88 V196 C420,180 330,214 262,250 C190,286 110,250 60,268Z", "RED")
        p.rect(420, 0, 2610, 40, "BAND")
    p.rect(20, 312, 280, 350, "BAND")
    p.path("M20,0 H520 C424,26 372,50 336,76 L196,190 L20,206Z", "INK")
    p.path("M286,80 C330,54 372,40 420,34 L340,72 L206,180 H138Z", "GLASS"); p.path("M312,64 L354,46 L186,180 H156Z", "SHINE")
    p.unclip()
    p.path("M98,214 L204,196 L222,208 L176,232 L88,232Z", "INK", 4); p.path("M116,218 L196,204 L170,224 L112,226Z", "WHITE")
    p.path("M52,276 Q110,262 168,276 L176,314", w=4); p.path(B, w=9)
    p.path("M402,100 Q408,92 418,92 H462 V178 H376 Q368,178 372,168Z", "GLASS", 6); p.path("M424,96 h16 l-26,78 h-16Z", "SHINE")
    d = "SHINE" if gwr else "BAND"
    p.rect(566, 72, 662, 282, d if gwr else "WHITE", 6, 5); p.glass(592, 94, 636, 184, 8, 5); p.button(680, 130)
    for i in range(8): x = 754+i*200; p.glass(x, 98, x+150, 186, 14, 6)
    p.rect(2400, 72, 2496, 282, d, 6, 6); p.glass(2426, 94, 2470, 184, 8, 5); p.button(2370, 130)
    p.line(250, 287, 2600, 287, 6)
    for x in (900, 1600): p.path(f"M{x},6 L{x+12},-8 H{x+300} L{x+312},6Z", "STEEL", 6)
    p.bellows(2600, 40, 30, 290)
    if T.FOLLOW:
        p.rect(2640, 12, 3300, 296, "FOREST" if gwr else "WHITE", 0, 9)
        if not gwr: p.rect(2645, 17, 3300, 40, "BAND"); p.rect(2645, 88, 3300, 196, "RED")
        for x in (2800, 3000): p.glass(x, 98, x+150, 186, 14, 6)
    return "".join(p.o)
def class800(): return _hitachi("gwr")
def class801(): return _hitachi("lner")

# ---- steam parts --------------------------------------------------------------------
def wheel(p, x, r, f, n=0, tyre="ROOF"):
    """Spoked wheel. The spokes have the colour f; dark spaces between them."""
    c = 384-r; n = n or max(8, int(r/7)); rim = r-15
    p.circ(x, c, r, "INK"); p.circ(x, c, r-4, tyre); p.circ(x, c, r-10, "INK"); p.circ(x, c, rim, f); p.circ(x, c, rim-9, "INK")
    for i in range(n):
        t = 2*math.pi*(i+.5)/n; p.line(x, c, x+(rim-6)*math.cos(t), c+(rim-6)*math.sin(t), max(4, r*.075), f)
    p.circ(x, c, r*.2, f); p.circ(x, c, r*.09, "SHINE", 3)
def weight(p, x, r, f):
    """Balance weight of a driving wheel."""
    c = 384-r; q = r-20; a = q*math.sin(.6); b = q*math.cos(.6)
    p.path(f"M{x-a:.0f},{c-b:.0f} A{q},{q} 0 0 1 {x+a:.0f},{c-b:.0f} Z", f)
def rod(p, x0, y0, x1, y1, w): p.line(x0, y0, x1, y1, w+7); p.line(x0, y0, x1, y1, w, "ROOF")
def motion(p, cyl, drv, r, f, lining="ORANGE"):
    """Cylinder, crosshead, connecting rod and coupling rod. cyl = (x0, x1)."""
    a, b = cyl; c = 384-r; pin = c+r*.27; y = min(c, 288); m = drv[1]
    p.rect(a, y-54, b, y+30, f, 8, 7); p.line(a+14, y-34, b-14, y-34, 3, lining); p.line(a+14, y+16, b-14, y+16, 3, lining)
    p.rect(b, y-14, b+16, y+14, "STEEL", 3, 5)
    cx = b+84; rod(p, b+16, y-20, cx+60, y-20, 5); rod(p, b+16, y, cx, y, 6)
    rod(p, drv[0], pin, drv[-1], pin, 11); rod(p, cx, y, m, pin, 11)
    rod(p, cx-6, y-46, m-r*.55, y-34, 5); rod(p, m-r*.55, y-34, m, pin, 6)
    p.path(f"M{m-r*.55-16:.0f},{y-70} H{m-r*.55+16:.0f} L{m-r*.55+10:.0f},{y-16} H{m-r*.55-10:.0f}Z", "STEEL", 5)
    p.rect(cx-18, y-16, cx+18, y+16, "STEEL", 4, 5)
    for x in drv: p.circ(x, pin, 12 if x != m else 17, "SHINE", 5)
def buffer(p, y=280, beam=(28, 60)):
    p.rect(beam[0], y-19, beam[1], y+19, "RED", 2, 6); p.rect(8, y-7, 28, y+7, "STEEL", 2, 5); p.rect(-4, y-22, 8, y+22, "ROOF", 4, 6)
def chimney(p, x, w, y0, y1, f="INK"):
    p.path(f"M{x-w*.55:.0f},{y1} Q{x-w*.4:.0f},{y1-8} {x-w*.4:.0f},{y1-14} L{x-w*.42:.0f},{y0+10} H{x+w*.42:.0f} L{x+w*.4:.0f},{y1-14} Q{x+w*.4:.0f},{y1-8} {x+w*.55:.0f},{y1}Z", f, 7)
    p.rect(x-w*.55, y0, x+w*.55, y0+10, "BAND", 4, 6)
def coach(p, x, low, up, roof="ROOF"):
    """A simple coach behind a steam locomotive."""
    p.path(f"M{x+50},276 H3400 V300 H{x+50}Z", "INK"); p.bogie(x+190, x+440)
    b = f"M{x},278 V50 Q{x+6},10 {x+60},6 H3400 V278Z"; p.path(b, low, 12); p.clip(b)
    p.rect(x-5, 0, 3400, 46, roof); p.rect(x-5, 80, 3400, 186, up); p.unclip()
    for a in range(x+70, 3300, 190): p.glass(a, 92, a+150, 174, 8, 6)
    p.line(x, 46, 3400, 46, 5); p.path(b, w=9); p.rect(x-24, 50, x, 270, "STEEL", 2, 6); p.rect(x-52, 284, x+52, 298, "INK", 3)       # the last part is the coupling

def old_coach(p, x, low, roof="ROOF"):
    """A short six-wheel coach with compartment doors, for an engine built before 1920."""
    p.path(f"M{x+24},286 H{x+676} V312 H{x+24}Z", "INK", 6); p.link(x-60, x+10, 285); p.link(x+690, x+760, 285)
    for c in (x+125, x+350, x+575):
        p.circ(c, 342, 42, "INK"); p.circ(c, 342, 28, "SHINE"); p.circ(c, 342, 12, "INK"); p.line(c-34, 308, c+34, 308, 8)
    p.rect(x, 82, x+700, 290, low, 16, 10)
    p.path(f"M{x-8},92 Q{x+2},56 {x+80},48 H{x+620} Q{x+698},56 {x+708},92Z", roof, 8)
    for a in (x+130, x+305, x+480, x+655): p.rect(a-70, 36, a-40, 52, "INK", 6)
    for a in (x+10, x+180, x+350, x+520):
        p.rect(a+52, 100, a+118, 282, low, 8, 5); p.glass(a+60, 112, a+110, 180, 14, 5)
        for q in (a+10, a+128): p.glass(q, 112, q+34, 180, 14, 5)
        p.rect(a+101, 196, a+111, 214, "YELLOW", 2, 3)
    p.line(x+8, 194, x+692, 194, 4, "YELLOW")

def tender8(p, x0, x1, f, line, text=None):
    """Eight-wheel tender of the East Coast engines."""
    p.path(f"M{x0-10},268 H{x1+10} V314 H{x0-10}Z", "INK", 6)
    n = [x0+84+i*(x1-x0-168)/3 for i in range(4)]
    for x in n: wheel(p, x, 63, f, 10)
    for x in n: p.path(f"M{x-54},290 H{x+54} L{x+22},310 L{x+16},346 H{x-16} L{x-22},310Z", "STEEL", 5); p.circ(x, 324, 9, "SHINE", 4)
    p.path(f"M{x0+60},44 L{x0+110},6 L{x0+180},-14 L{x0+260},0 L{x0+340},-14 L{x0+430},8 L{x0+480},44Z", "INK", 5)
    b = f"M{x0},272 V4 H{x0+56} Q{x0+70},30 {x0+110},32 H{x1-6} Q{x1},32 {x1},42 V272Z"
    p.path(b, f, 9); p.line(x0+90, 66, x1, 66, 5)
    _frame(p, x0+22, 88, x1-22, 246, line, 5, 12)
    if text: p.text((x0+x1)/2, 190, text, 56, "YELLOW")
    p.rect(x1, 282, x1+18, 298, "STEEL", 2, 5); p.rect(x1+18, 268, x1+30, 312, "ROOF", 4, 6)

def _pacific(kind):
    """The two East Coast express engines: Flying Scotsman (A3) and Tornado (A1)."""
    p = Pen(); a3 = kind == "a3"; f = "GREEN" if a3 else "LEAF"; ln = "ORANGE" if a3 else "WHITE"
    lead, drv, trail, r = (130, 320), (500, 721, 942), 1222, 101
    p.rail(-30, 5200)
    p.path("M36,248 H170 L230,196 H1390 V262 H1300 L1240,306 H1050 L1010,322 H84 L36,300Z", "INK", 6)
    # boiler, smokebox
    p.path("M430,10 L930,-2 L1200,-8 V236 H1000 L960,190 H430Z", f, 9)
    p.path("M206,16 Q206,8 214,8 H436 V192 H206Z", "INK", 9); p.path("M206,40 Q190,98 206,160Z", "BAND", 6)
    for x in (438, 600, 770, 936): p.line(x, 10 if x < 500 else 4, x, 188, 5, ln)
    if a3: chimney(p, 316, 104, -22, 10); p.path("M838,-2 Q840,-24 870,-24 H900 Q930,-24 934,-2Z", f, 7)
    else: chimney(p, 316, 112, -20, 10); p.path("M800,0 Q802,-20 826,-20 H870 Q894,-20 896,0Z", f, 7)
    for x in (1040, 1066): p.rect(x-6, -26, x+6, -8, "YELLOW", 2, 4)
    p.line(470, 62, 1190, 56, 5, "YELLOW")
    # running plate and splashers
    for x in drv: p.path(f"M{x-92},196 A104,104 0 0 1 {x+92},196Z", f, 7)
    p.path("M130,232 Q176,228 196,196 H1392 V212 H206 Q184,244 130,248 H34 V232Z", "BAND", 6)
    p.path("M150,232 H206 V300 H166Z", "INK", 4)
    for x in lead: wheel(p, x, 48, f, 10)
    wheel(p, trail, 56, f, 10)
    for x in drv: wheel(p, x, r, f, 16); weight(p, x, r, f)
    p.path(f"M{trail-60},296 H{trail+60} L{trail+18},312 L{trail+12},344 H{trail-12} L{trail-18},312Z", "STEEL", 6); p.circ(trail, 328, 9, "SHINE", 4)
    motion(p, (196, 322), drv, r, f, ln)
    if a3:                                                      # small smoke deflectors; curved nameplate over the middle wheel
        p.path("M222,30 Q222,20 234,20 H420 Q430,20 430,30 V112 H222Z", f, 8); _frame(p, 234, 32, 418, 100, ln, 4, 6)
        d = "M625,183 A118,118 0 0 1 817,183"
    else:                                                       # large side plates with the nameplate
        p.path("M150,196 V78 Q152,40 196,38 H352 V196Z", f, 9); _curve(p, "M168,184 V86 Q170,56 200,54 H336 V184Z", ln, 4)
        p.rect(188, 96, 326, 124, "RED", 3, 6); p.line(204, 110, 310, 110, 4, "YELLOW"); p.line(226, 150, 306, 150, 5)
        d = None
    if d: _curve(p, d, "INK", 32); _curve(p, d, "YELLOW", 22); _curve(p, d, "RED", 13)
    # front
    buffer(p); p.circ(64, 212, 14, "WHITE", 6); p.line(64, 226, 64, 238, 6)
    # cab
    p.path("M1194,236 V-4 Q1194,-16 1210,-18 H1412 L1404,16 H1392 V236Z", f, 9); p.path("M1190,-2 Q1194,-20 1214,-22 H1412 L1408,4 H1192Z", "INK", 5)
    for a, b in ((1228, 1296), (1306, 1372)): p.glass(a, 40, b, 108, 5, 6)
    _frame(p, 1210, 124, 1378, 222, ln, 4); p.text(1294, 190, "60103" if a3 else "60163", 50, "YELLOW")
    p.line(1356, 240, 1356, 338, 6); p.line(1392, 236, 1392, 338, 6); p.line(1348, 292, 1398, 292, 9); p.line(1348, 338, 1398, 338, 9)
    p.rect(1400, 110, 1440, 262, "INK", 3)
    tender8(p, 1440, 2130 if a3 else 2190, f, ln)
    if T.FOLLOW: coach(p, 2200 if a3 else 2260, "RED", "IVORY" )
    return "".join(p.o)
def flying_scotsman(): return _pacific("a3")
def tornado(): return _pacific("a1")

def black_five():
    p = Pen(); p.rail(-30, 5200); f, ln = "BAND", "RED"; drv, r = (500, 713, 957), 91
    p.path("M36,246 H190 L236,206 H1130 V262 H1070 L1040,300 H84 L36,300Z", "INK", 6)
    p.path("M400,18 L800,4 V214 H400Z", f, 9); p.path("M800,4 H1000 V236 H840 L800,200Z", f, 9)
    p.path("M200,26 Q200,18 208,18 H404 V200 H200Z", "INK", 9); p.path("M200,48 Q184,106 200,166Z", "BAND", 6)
    for x in (406, 560, 700, 806): p.line(x, 20 if x < 500 else 12, x, 196, 5, ln)
    chimney(p, 300, 84, -20, 20); p.path("M620,10 Q622,-16 648,-16 H690 Q714,-16 716,8Z", f, 7); p.rect(520, -2, 566, 14, f, 4, 6)
    for x in (860, 884): p.rect(x-6, -14, x+6, 4, "YELLOW", 2, 4)
    p.line(420, 70, 996, 60, 5, "ROOF")
    for x in drv: p.path(f"M{x-84},204 A96,96 0 0 1 {x+84},204Z", f, 7); _curve(p, f"M{x-66},200 A78,78 0 0 1 {x+66},200", ln, 4)
    p.path("M150,236 L196,202 H1136 V218 H204 L160,250 H34 V236Z", "BAND", 6)
    for x in (120, 318): wheel(p, x, 50, "SHINE", 10)
    for x in drv: wheel(p, x, r, "SHINE", 15); weight(p, x, r, "SHINE")
    motion(p, (178, 300), drv, r, f, ln)
    buffer(p); p.circ(64, 214, 14, "WHITE", 6); p.line(64, 228, 64, 240, 6)
    p.path("M996,238 V6 Q996,-6 1010,-8 H1168 L1160,20 H1144 V238Z", f, 9); p.path("M990,8 Q994,-12 1012,-14 H1172 L1168,10Z", "INK", 5)
    for a, b in ((1014, 1066), (1076, 1128)): p.glass(a, 48, b, 112, 5, 6)
    _frame(p, 1010, 126, 1132, 222, ln, 4); p.text(1071, 188, "45407", 40, "WHITE")
    p.line(1110, 242, 1110, 338, 6); p.line(1144, 238, 1144, 338, 6); p.line(1102, 292, 1150, 292, 9); p.line(1102, 338, 1150, 338, 9)
    p.rect(1146, 110, 1186, 262, "INK", 3)
    # tender
    p.path("M1176,266 H1930 V314 H1176Z", "INK", 6)
    for x in (1290, 1518, 1747): wheel(p, x, 63, "SHINE", 10)
    for x in (1290, 1518, 1747): p.path(f"M{x-54},290 H{x+54} L{x+22},310 L{x+16},346 H{x-16} L{x-22},310Z", "STEEL", 5); p.circ(x, 324, 9, "SHINE", 4)
    p.path("M1260,60 L1310,20 L1390,2 L1470,16 L1560,4 L1640,26 L1680,60Z", "INK", 5)
    for x, y in ((1330, 22), (1420, 16), (1520, 20), (1600, 26)): p.path(f"M{x},{y} l14,-7 l9,9 l-11,8Z", "SHINE")
    p.path("M1186,270 V30 H1240 L1270,56 H1900 Q1920,58 1920,74 V270Z", f, 9); _frame(p, 1208, 96, 1898, 246, ln, 5, 12)
    p.rect(1920, 276, 1938, 292, "STEEL", 2, 5); p.rect(1938, 262, 1950, 306, "ROOF", 4, 6)
    if T.FOLLOW: coach(p, 1990, "RED", "RED")
    return "".join(p.o)

def fairburn():
    p = Pen(); p.rail(-30, 5200); f, ln = "BAND", "RED"; drv, r = (392, 627, 862), 88
    p.path("M36,246 H1386 V300 H36Z", "INK", 6)
    p.path("M330,20 L720,8 H1000 V210 H330Z", f, 9); p.line(720, 12, 720, 120, 5, ln); p.path("M150,28 Q150,20 158,20 H336 V214 H150Z", "INK", 9); p.path("M150,50 Q134,110 150,172Z", "BAND", 6)
    chimney(p, 246, 80, -20, 22); p.path("M520,16 Q522,-12 548,-12 H588 Q612,-12 614,12Z", f, 7)
    for x in (756, 780): p.rect(x-6, -14, x+6, 10, "YELLOW", 2, 4)
    for x in (338, 470): p.line(x, 22, x, 120, 5, ln)
    p.path("M100,240 L150,206 H1386 V224 H160 L112,254 H34 V240Z", "BAND", 6)
    for x in (120, ): wheel(p, x, 50, "SHINE", 10)
    for x in (1098, 1297): wheel(p, x, 50, "SHINE", 10)
    p.path("M1050,300 H1345 L1325,318 H1070Z", "STEEL", 6)
    for x in drv: wheel(p, x, r, "SHINE", 14); weight(p, x, r, "SHINE")
    p.path("M330,96 H1000 V222 H760 L740,204 H430 L410,222 H330Z", f, 9); _frame(p, 350, 112, 980, 190, ln, 5, 10)   # side tank
    motion(p, (170, 288), drv, r, f, ln)
    buffer(p); p.circ(64, 216, 14, "WHITE", 6); p.line(64, 230, 64, 242, 6)
    p.path("M992,236 V8 Q992,-4 1006,-6 H1236 L1232,20 H1222 V96 H1380 V236Z", f, 9); p.path("M986,10 Q990,-10 1010,-12 H1242 L1238,12Z", "INK", 5)
    p.path("M1240,96 Q1250,62 1290,58 H1372 V96Z", "INK", 6)
    p.glass(1012, 48, 1066, 112, 5, 6); p.rect(1086, 44, 1136, 232, "INK", 6, 5); p.glass(1152, 48, 1206, 112, 5, 6)
    _frame(p, 1240, 114, 1364, 220, ln, 4); p.text(1302, 180, "42073", 40, "WHITE")
    p.line(1078, 240, 1078, 338, 6); p.line(1144, 240, 1144, 300, 6); p.line(1070, 292, 1150, 292, 9)
    p.rect(1386, 262, 1398, 300, "RED", 2, 5); p.rect(1398, 274, 1412, 288, "STEEL", 2, 5); p.rect(1412, 258, 1424, 304, "ROOF", 4, 6)
    if T.FOLLOW: coach(p, 1470, "RED", "IVORY")
    return "".join(p.o)

def stepney():
    p = Pen(); p.rail(-30, 5200); f, e = "YELLOW", "FOREST"; W = (196, 379, 562); r = 61
    p.path("M36,262 H790 V306 H36Z", "RED", 6)
    p.path("M132,96 H470 V240 H132Z", f, 8); p.path("M96,100 Q96,92 104,92 H206 V246 H96Z", "INK", 8); p.path("M96,120 Q82,168 96,220Z", "BAND", 6)
    chimney(p, 150, 62, 10, 94); p.path("M126,22 H174", w=4); p.rect(118, 14, 182, 26, "YELLOW", 4, 6)     # copper cap
    p.path("M330,96 V70 Q332,42 366,42 Q400,42 402,70 V96Z", f, 7); p.rect(355, 24, 377, 44, "YELLOW", 3, 5)   # dome
    p.rect(30, 244, 800, 264, e, 3, 6)
    for x in W: wheel(p, x, r, f, 10)
    p.path("M210,128 H508 V246 H210Z", e, 9); p.rect(228, 146, 490, 230, f, 8); _frame(p, 228, 146, 490, 230, "RED", 5, 8); p.text(359, 205, "STEPNEY", 46, "INK")
    rod(p, W[0], 340, W[2], 340, 10)
    for x in W: p.circ(x, 340, 12, "SHINE", 5)
    p.path("M504,250 V52 H706 V250Z", e, 9); p.path("M492,54 Q606,20 722,54 V66 H492Z", "WHITE", 7)
    p.circ(560, 112, 25, "GLASS", 6); p.rect(612, 82, 676, 246, "INK", 6, 6); _frame(p, 522, 156, 598, 232, "RED", 4, 6); p.rect(528, 162, 592, 226, f, 5); p.text(560, 211, "55", 44, "INK")
    p.path("M706,250 V136 H790 V250Z", e, 9); p.rect(722, 154, 774, 234, f, 6); _frame(p, 722, 154, 774, 234, "RED", 4, 6); p.path("M712,134 L730,112 H770 L784,134Z", "INK", 5)
    p.line(612, 270, 612, 336, 6); p.line(668, 270, 668, 336, 6); p.line(604, 334, 676, 334, 9)
    buffer(p, 286); p.circ(62, 224, 13, "WHITE", 6)
    p.rect(792, 267, 804, 305, "RED", 2, 5); p.rect(804, 279, 818, 293, "STEEL", 2, 5); p.rect(818, 264, 830, 308, "ROOF", 4, 6)
    if T.FOLLOW:
        p.path("M880,276 H3000 V300 H880Z", "INK"); p.bogie(1010, 1230); p.link(810, 890, 286)
        p.path("M860,278 V74 Q864,44 900,40 H3000 V278Z", "UMBER", 9); p.rect(866, 45, 3000, 74, "WHITE")
        for a in range(900, 2600, 170): p.glass(a, 100, a+60, 180, 6, 6); p.glass(a+72, 100, a+132, 180, 6, 6); p.line(a+150, 80, a+150, 272, 4)
    return "".join(p.o)

def river_irt():
    """Narrow gauge: drawn about two times larger than the other trains."""
    p = Pen(); p.rail(-30, 5200); f, ln = "GREEN", "YELLOW"; W = (330, 470, 610, 750); r = 58
    p.path("M40,246 H1090 V300 H40Z", "INK", 6)
    p.path("M250,64 H800 V232 H250Z", f, 9); p.path("M112,70 Q112,60 122,60 H256 V240 H112Z", "INK", 9); p.path("M112,90 Q94,146 112,206Z", "BAND", 6)
    for x in (258, 430, 610, 780): p.line(x, 68, x, 226, 5, ln)
    chimney(p, 186, 74, -20, 62); p.rect(142, -28, 230, -14, "YELLOW", 5, 6)
    p.path("M480,64 V34 Q484,2 522,2 Q560,2 564,34 V64Z", f, 7); p.path("M330,64 V44 Q332,28 354,28 H384 Q402,28 404,44 V64Z", f, 7)
    p.line(276, 108, 796, 108, 5, "ROOF")
    p.path("M34,236 H1090 V254 H34Z", "RED", 6)
    for x in W: wheel(p, x, r, f, 9)
    wheel(p, 940, 46, f, 8)
    p.rect(150, 246, 270, 318, f, 8, 7); p.line(164, 264, 256, 264, 3, ln); p.line(164, 302, 256, 302, 3, ln)
    rod(p, 272, 284, 380, 284, 6); rod(p, 380, 284, 610, 340, 9); rod(p, W[0], 340, W[3], 340, 10); p.rect(364, 268, 396, 300, "STEEL", 4, 5)
    for x in W: p.circ(x, 340, 12, "SHINE", 5)
    p.path("M800,240 V60 H1000 V240Z", f, 9); p.path("M784,62 Q900,26 1040,58 V72 H784Z", "INK", 6)
    p.glass(826, 92, 880, 150, 8, 6); p.path("M910,238 V120 Q914,92 944,92 H1000 V238Z", "INK", 5); _frame(p, 818, 166, 892, 224, ln, 4, 6)
    p.rect(560, 150, 720, 180, "RED", 3, 6); p.line(580, 165, 700, 165, 4, "YELLOW")
    buffer(p, 276); p.circ(66, 212, 14, "WHITE", 6)
    # tender
    p.path("M1050,262 H1500 V304 H1050Z", "INK", 6)
    for x in (1130, 1270, 1410): wheel(p, x, 46, f, 8)
    p.path("M1090,112 L1140,76 L1230,60 L1320,72 L1400,62 L1450,112Z", "INK", 5)
    p.path("M1060,266 V110 H1490 V266Z", f, 9); _frame(p, 1080, 130, 1470, 246, ln, 5, 10)
    for x in (1130, 1270, 1410): p.rect(x-26, 288, x+26, 322, "STEEL", 5, 5)
    p.rect(1490, 278, 1520, 294, "STEEL", 2, 5)
    if T.FOLLOW:
        for x in (1540, 2300):
            p.link(x-50, x+40, 286)
            p.path(f"M{x+30},290 H{x+710} V312 H{x+30}Z", "INK"); p.bogie(x+110, x+240, 34); p.bogie(x+500, x+630, 34)
            p.rect(x, 60, x+740, 292, "GREEN", 10, 9); p.rect(x-6, 42, x+746, 66, "ROOF", 8, 7); p.rect(x+16, 96, x+724, 196, "IVORY", 6)
            for a in range(x+30, x+700, 174): p.glass(a, 100, a+140, 190, 8, 6)
    return "".join(p.o)

# folder: (shapes, title, background ink, title ink, portrait (scale, tx), landscape (scale, tx), cut-out x0, x1)
MORE = {
    "tram-cr4000":        (tram,       "Wimbledon",  "BLUE",   "WHITE", (1.45, 62), (1.20, 88), 30, 1504),
    "tram-variobahn":     (variobahn,  "Croydon",    "YELLOW", "INK",   (1.45, 62), (1.20, 88), 30, 1494),
    "bus-routemaster":    (routemaster, "London",    "IVORY",  "RED",   (1.02, 80), (1.45, 200), 30, 1035),
    "dlr-b23":            (dlr,        "Woolwich",   "BLUE",   "WHITE", (1.45, 62), (1.18, 88), 0, 1810),
    "elizabeth-class345": (class345,   "Abbey Wood", "SKY",    "WHITE", (1.40, 62), (1.10, 88), 30, 2412),
    "bakerloo-1972":      (tube1972,   "Bakerloo",   "WHITE",  "UMBER", (1.70, 50), (1.36, 80), 20, 1655),
    "swr-class701":       (class701,   "Waterloo",   "YELLOW", "INK",   (1.45, 62), (1.20, 88), 0, 2058),
    "gwr-class800":       (class800,   "Paddington", "IVORY",  "INK",   (1.40, 62), (1.06, 88), 0, 2642),
    "lner-class801":      (class801,   "King’s Cross", "ROOF", "INK",   (1.40, 62), (1.06, 88), 0, 2642),
    "flying-scotsman":    (flying_scotsman, "Scotsman", "CREAM", "INK", (1.32, 84), (0.80, 70), -14, 2170),
    "tornado":            (tornado,    "Tornado",    "RED",    "WHITE", (1.32, 84), (0.78, 70), -14, 2230),
    "jacobite":           (black_five, "Jacobite",   "RED",    "WHITE", (1.32, 84), (0.86, 70), -14, 1960),
    "bluebell-stepney":   (stepney,    "Bluebell",   "GREEN",  "WHITE", (1.33, 62), (1.30, 100), -14, 840),
    "lakeside-42073":     (fairburn,   "Lakeside",   "IVORY",  "INK",   (1.32, 84), (1.10, 90), -14, 1434),
    "ravenglass-river-irt": (river_irt, "Ravenglass", "YELLOW", "INK",   (1.32, 70), (1.10, 90), -14, 1524),
}
