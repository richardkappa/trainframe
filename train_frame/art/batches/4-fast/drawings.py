"""Batch 4: fast trains and sleepers. Nine new shapes and nine versions. 1 unit = 1 cm, rail top at y = 384."""
import trains as T
from icons import FAST, WB, WT, Y0, Y1, _door, _window, avanti805, fast
from shapes.turbostar import CUT as TURBO_CUT, turbostar
from trainart import C, Pen

def _curve(p, d, ink, w): p.o.append(f'<path d="{d}" fill="none" stroke="{C[ink]}" stroke-width="{w}" stroke-linejoin="round"/>')
def _pod(p, x, w=300, ink="STEEL", y=8): p.path(f"M{x},{y} L{x+12},{y-14} H{x+w} L{x+w+12},{y}Z", ink, 6)
def _panto(p, x, y=8):
    p.rect(x-60, y-10, x+110, y+4, "STEEL", 3, 6); p.line(x, y-10, x+88, y-28, 7); p.line(x+88, y-28, x+10, y-46, 7); p.line(x-34, y-46, x+54, y-46, 9)
def _door1(p, x, ink, w=92, y0=72, y1=282):
    """One door leaf with a window, a button and a yellow step."""
    p.rect(x, y0, x+w, y1, ink, 6, 5); p.glass(x+w/2-22, y0+22, x+w/2+22, 184, 8, 5); p.button(x+w+16, 130); p.rect(x-2, y1-3, x+w+2, y1+3, "YELLOW", 0, 3)

# ---- Hitachi: Class 802, 803 and 807 have the shape of the 800; the 810 has a shorter nose ---------
def hitachi(body, door, band=None, paint=None, roof="BAND", low="BAND", electric=False, nose=None):
    """band: colour round the windows. paint(p): more shapes, cut at the edge of the body. nose: colour below the windscreen."""
    p = Pen(); B = T.CAB805; p.rail(); p.path("M246,282 H2600 V306 H246Z", "INK")
    if electric: p.box(780, 1000, 346, "panels"); p.box(1080, 1240, 350, "vent"); p.box(1320, 1560, 346, "panels"); p.box(1640, 1800, 340, "louvre")
    else: p.box(760, 940, 350, "panels"); p.box(956, 1250, 354, "louvre"); p.box(1266, 1380, 354, "fan"); p.box(1396, 1640, 350, "panels"); p.box(1656, 1830, 342, "vent")
    p.bogie(390, 650); p.bogie(2020, 2280); p.path(B, body, 12); p.clip(B)
    if nose: p.path("M20,180 H206 C190,220 170,250 168,276 V350 H20Z", nose)
    if band: p.rect(690, 88, 2610, 196, band)
    if paint: paint(p)
    p.rect(420, 0, 2610, 40, roof); p.rect(20, 312, 280, 350, low)
    p.path("M20,0 H520 C424,26 372,50 336,76 L196,190 L20,206Z", "INK")
    p.path("M286,80 C330,54 372,40 420,34 L340,72 L206,180 H138Z", "GLASS"); p.path("M312,64 L354,46 L186,180 H156Z", "SHINE"); p.unclip()
    p.path("M98,214 L204,196 L222,208 L176,232 L88,232Z", "INK", 4); p.path("M116,218 L196,204 L170,224 L112,226Z", "WHITE")
    p.path("M52,276 Q110,262 168,276 L176,314", w=4); p.path(B, w=9)
    p.path("M402,100 Q408,92 418,92 H462 V178 H376 Q368,178 372,168Z", "GLASS", 6); p.path("M424,96 h16 l-26,78 h-16Z", "SHINE")
    _door1(p, 566, door, 96)
    for i in range(8): x = 754+i*200; p.glass(x, 98, x+150, 186, 14, 6)
    _door1(p, 2400, door, 96); p.line(250, 287, 2600, 287, 6)
    for x in (900, 1600): _pod(p, x, y=6)
    p.bellows(2600, 40, 30, 290)
    if T.FOLLOW:
        p.path("M2640,12 H3300 V296 H2640Z", body, 9); p.rect(2645, 17, 3300, 40, roof)
        if band: p.rect(2645, 88, 3300, 196, band)
        for x in (2800, 3000): p.glass(x, 98, x+150, 186, 14, 6)
    return "".join(p.o)

def class807(): return T.class805()                       # same look; only the length of the train is different

def class803():
    return hitachi("BLUE", "PALE", band="INK", roof="NAVY", electric=True,
                   paint=lambda p: p.path("M690,88 H640 L570,196 H690Z", "INK"))

def class802_hull():
    def paint(p):                                                      # a band of a different colour below the windows of each car
        p.path("M20,180 H206 C190,220 170,250 168,276 V350 H20Z", "STEEL"); p.rect(690, 212, 2610, 258, "ROSE"); p.path("M700,212 H640 L600,258 H700Z", "ROSE")
    return hitachi("MIDNIGHT", "PALE", paint=paint)

def _tpe(p, x, y0=0, y1=281):
    """Sloping stripes behind the cab: dark blue, purple-red, blue, light blue."""
    s = (y1-y0)*.42
    for ink, a, b in (("MIDNIGHT", 0, 96), ("ROSE", 96, 136), ("BLUE", 136, 190), ("PASTEL", 190, 226)):
        p.path(f"M{x+a+s:g},{y0} H{x+b+s:g} L{x+b:g},{y1} H{x+a:g}Z", ink)

def class802_tpe():
    def paint(p): p.path("M20,0 H470 L340,310 H20Z", "ROOF"); _tpe(p, 690)
    return hitachi("ROOF", "MIDNIGHT", paint=paint)

CAB810 = ("M2400,12 L500,12 C392,13 318,30 262,66 L118,176 C80,208 58,236 54,272 V314 Q54,330 74,336 L108,344 H212 L240,296 H2400Z")
def class810():
    p = Pen(); p.rail(); p.path("M236,282 H2400 V306 H236Z", "INK")
    p.box(700, 900, 350, "panels"); p.box(916, 1230, 356, "louvre"); p.box(1246, 1360, 356, "fan"); p.box(1376, 1660, 350, "panels")
    p.bogie(356, 616); p.bogie(1836, 2096); p.path(CAB810, "PLUM", 12); p.clip(CAB810)
    p.path("M700,0 H760 L648,280 H591Z", "PALE"); p.path("M782,0 H806 L697,280 H673Z", "PALE")
    p.rect(380, 0, 2410, 38, "BAND"); p.rect(20, 314, 270, 350, "BAND"); p.rect(860, 246, 2410, 256, "PALE")
    p.path("M20,0 H470 C386,22 336,46 304,72 L186,176 L20,196Z", "INK")
    p.path("M258,76 C300,50 338,38 380,32 L306,70 L194,164 H136Z", "GLASS"); p.path("M284,60 L322,44 L176,164 H152Z", "SHINE")
    p.unclip()
    p.path("M116,190 L198,176 L214,186 L186,206 C150,216 124,232 98,254 L78,258 C82,232 94,210 116,190Z", "INK", 4)       # long lamp
    _curve(p, "M126,198 L190,186 M118,206 Q100,222 92,244", "WHITE", 8)
    p.path("M54,282 Q110,268 164,282 L172,316", w=4); p.path(CAB810, w=9)
    p.path("M366,100 Q372,92 382,92 H424 V178 H340 Q332,178 336,168Z", "GLASS", 6); p.path("M390,96 h15 l-25,78 h-15Z", "SHINE")
    _door1(p, 500, "PALE")
    for i in range(7): x = 836+i*188; p.glass(x, 98, x+140, 186, 14, 6)
    _door1(p, 2210, "PALE"); p.line(240, 287, 2400, 287, 6)
    for x in (860, 1500): _pod(p, x, y=6)
    p.bellows(2400, 40, 30, 290)
    if T.FOLLOW:
        p.path("M2440,12 H3100 V296 H2440Z", "PLUM", 9); p.rect(2445, 17, 3100, 38, "BAND"); p.rect(2445, 246, 3100, 256, "PALE")
        for x in (2560, 2748): p.glass(x, 98, x+140, 186, 14, 6)
    return "".join(p.o)

# ---- Voyager and Meridian: Class 220, 221 and 222 ------------------------------------------------------
CAB220 = ("M2385,12 L420,12 C346,13 300,26 262,58 L150,172 L74,214 Q54,226 54,252 V316 Q54,334 74,338 L104,344 H200 L228,292 H2385Z")
CAB222 = ("M2385,12 L440,12 C352,13 296,34 254,72 L142,186 C98,214 60,238 54,274 V316 Q54,334 74,338 L104,344 H200 L228,292 H2385Z")
def voyager(outline, body, door, front, paint=None, band="INK", roof="STEEL", low="STEEL"):
    """front: colour below the windscreen. band: round the windows, or None."""
    round_nose = outline is CAB222; p = Pen(); p.rail(); p.path("M224,278 H2385 V304 H224Z", "INK")
    p.box(700, 860, 350, "louvre"); p.box(876, 1190, 358, "panels"); p.box(1206, 1320, 358, "fan"); p.box(1336, 1500, 352, "vent"); p.box(1516, 1690, 348, "panels")
    p.bogie(330, 555); p.bogie(1840, 2065); p.path(outline, body, 12); p.clip(outline)
    if band: p.rect(590, 86, 2400, 198, band)
    if paint: paint(p)
    p.rect(330, 0, 2400, 40, roof)
    if round_nose:
        p.path("M20,0 H400 C330,26 300,50 272,82 L176,196 L20,226Z", "INK"); p.path("M20,220 L176,196 C196,236 196,280 180,316 H20Z", front)
        p.path("M228,96 C262,62 290,44 330,34 L276,78 L184,184 H140Z", "GLASS"); p.path("M258,66 L286,50 L170,184 H152Z", "SHINE")
    else:
        p.path("M20,0 H380 C320,24 292,50 270,76 L186,184 L20,226Z", "INK"); p.path("M20,234 L186,180 C206,226 206,276 188,316 H20Z", front)
        p.path("M236,86 C262,58 284,44 312,36 L270,74 L186,172 H150Z", "GLASS"); p.path("M254,68 L276,52 L176,172 H160Z", "SHINE")
    p.rect(20, 316, 260, 350, low); p.unclip()
    _curve(p, "M176,196 C196,236 196,280 180,316" if round_nose else "M186,180 C206,226 206,276 188,316", "INK", 4)
    y = 222 if round_nose else 216
    p.path(f"M104,{y} L170,{y-20} L182,{y-6} L150,{y+18} L94,{y+18}Z", "INK", 4); p.circ(120, y+7, 7, "WHITE"); p.circ(146, y+2, 7, "WHITE")
    p.line(56, 316, 212, 316, 4); p.path(outline, w=9)
    p.path("M328,96 Q334,88 344,88 H384 V178 H304 Q296,178 300,168Z", "GLASS", 6); p.path("M350,92 h14 l-24,82 h-14Z", "SHINE")
    _door1(p, 442, door)
    for i in range(8): x = 616+i*190; p.glass(x, 98, x+142, 186, 16, 6)
    _door1(p, 2180, door); p.line(228, 283, 2385, 283, 6)
    p.rect(1240, 58, 1253, 74, "ORANGE", 2, 3)
    for x in (640, 1160, 1680): _pod(p, x, 360)
    p.bellows(2385, 44, 32, 288)
    if T.FOLLOW:
        p.path("M2429,12 H3100 V292 H2429Z", body, 9); p.rect(2434, 17, 3100, 40, roof)
        if band: p.rect(2434, 86, 3100, 198, band)
        for x in (2560, 2750): p.glass(x, 98, x+142, 186, 16, 6)
    return "".join(p.o)

def class220():
    def paint(p):                                                                          # dark red sweep at the cab end
        p.path("M20,0 H790 L768,40 C708,131 568,234 420,281 H240 V320 H20Z", "UMBER"); _curve(p, "M790,8 L772,40 C712,132 572,236 440,276", "ROSE", 14)
    return voyager(CAB220, "ROOF", "ROSE", "YELLOW", paint, band="BAND")

def class221_gc():
    def paint(p): p.rect(190, 222, 2400, 256, "ORANGE")
    return voyager(CAB220, "INK", "ORANGE", "ORANGE", paint, band="BAND", roof="BAND")

def class222_emr():
    def paint(p): p.path("M642,40 H700 L589,280 H531Z", "PALE"); p.path("M722,40 H746 L635,280 H611Z", "PALE"); p.rect(760, 246, 2400, 256, "PALE")
    return voyager(CAB222, "PLUM", "PALE", "YELLOW", paint, band=None, roof="BAND")

def class222_lumo(): return voyager(CAB222, "BLUE", "PALE", "YELLOW", None, band="INK", roof="NAVY", low="NAVY")

# ---- Class 180 Adelante: a long round nose -----------------------------------------------------------------
CAB180 = ("M2371,14 L540,14 C420,15 330,40 262,92 L150,186 C92,216 58,244 54,284 V318 Q54,334 74,338 L104,344 H222 L250,292 H2371Z")
def class180():
    p = Pen(); p.rail(); p.path("M246,278 H2371 V304 H246Z", "INK")
    p.box(740, 900, 352, "louvre"); p.box(916, 1230, 358, "panels"); p.box(1246, 1366, 358, "fan"); p.box(1382, 1660, 350, "vent")
    p.bogie(380, 640); p.bogie(1810, 2070); p.path(CAB180, "INK", 12); p.clip(CAB180)
    p.rect(520, 88, 2380, 200, "BAND"); p.rect(400, 0, 2380, 40, "BAND")
    p.path("M20,268 C130,214 260,222 420,222 H2380 V258 H420 C300,258 220,262 170,350 H20Z", "ORANGE")
    p.path("M20,322 H270 V350 H20Z", "BAND")
    p.path("M250,110 C310,64 370,42 440,34 L352,78 L228,190 H164Z", "GLASS"); p.path("M296,78 L340,56 L200,190 H180Z", "SHINE"); p.unclip()
    _curve(p, "M150,186 L240,196 L356,84 C392,58 440,40 500,30", "STEEL", 5)
    p.path("M102,226 L170,206 L186,216 L150,240 L92,244Z", "WHITE", 5); p.circ(134, 226, 7, "STEEL", 3)
    p.path("M56,300 Q110,286 166,300", w=4); p.path(CAB180, w=9)
    p.path("M414,102 Q420,94 430,94 H470 V178 H388 Q380,178 384,168Z", "GLASS", 6); p.path("M436,98 h14 l-24,76 h-14Z", "SHINE")
    _door1(p, 548, "ORANGE")
    for i in range(7): x = 726+i*196; p.glass(x, 100, x+150, 188, 14, 6)
    _door1(p, 2180, "ORANGE"); p.line(250, 283, 2371, 283, 6)
    for x in (700, 1200, 1700): _pod(p, x, 340)
    p.bellows(2371, 44, 34, 288)
    if T.FOLLOW:
        p.path("M2415,14 H3100 V292 H2415Z", "INK", 9); p.rect(2420, 88, 3100, 200, "BAND"); p.rect(2420, 222, 3100, 258, "ORANGE")
        for x in (2540, 2736): p.glass(x, 100, x+150, 188, 14, 6)
    return "".join(p.o)

# ---- Desiro with a flat front: Class 360 (electric) and 185 (diesel) -----------------------------------------
def desiro_flat(end, body, door, front, bogies, doors, windows, paint=None, roof="ROOF", diesel=False, band=None, skirt="STEEL"):
    """end: end of the first car. doors: left end of each door, 150 wide. windows: (left, right)."""
    D = (f"M{end},10 H216 C172,11 146,24 130,56 L86,186 Q66,224 62,262 V318 Q62,334 78,338 L98,342 H182 L208,292 H{end}Z")
    p = Pen(); p.rail(); p.path(f"M204,276 H{end} V302 H204Z", "INK")
    a, b = bogies[0]+bogies[1]//2+100, bogies[2]-bogies[1]//2-100
    if diesel: q = (b-a)/4; p.tank(a, a+64); p.box(a+80, a+q+40, 354, "louvre"); p.box(a+q+56, a+2.4*q, 360, "panels"); p.box(a+2.4*q+16, a+3.2*q, 358, "fan"); p.box(a+3.2*q+16, b, 350, "vent")
    else: q = (b-a)/3; p.box(a, a+q-40, 346, "panels"); p.box(a+q-20, a+2*q-30, 352, "louvre"); p.box(a+2*q-10, b, 342, "panels")
    for c in (bogies[0], bogies[2]): p.bogie(c-bogies[1]//2, c+bogies[1]//2)
    p.coupler(); p.path(D, body, 12); p.clip(D)
    if band: p.rect(300, 88, end+10, 200, band)
    if paint: paint(p)
    p.rect(190, 0, end+10, 44, roof)
    p.path("M20,0 H232 C196,18 182,36 172,60 L122,190 H20Z", "INK"); p.path("M20,190 H122 C132,226 128,266 112,300 H20Z", front); p.path("M20,300 H220 V350 H20Z", skirt)
    p.path("M196,24 C172,34 160,50 152,68 L112,178 H98 L142,62 C150,44 160,32 176,24Z", "SHINE"); p.unclip()
    _curve(p, "M122,190 C132,226 128,266 112,300", "INK", 4); p.line(64, 300, 206, 300, 4)
    p.path("M80,216 H112 Q118,216 117,222 L112,246 H74Z", "INK", 3); p.circ(97, 231, 8, "WHITE"); p.path(D, w=9)
    p.path("M206,92 Q208,86 216,86 H222 V178 H176 Q170,178 172,170Z", "GLASS", 5)
    p.rect(238, 68, 312, 274, body, 4, 4.5); p.glass(254, 90, 296, 178, 4, 6); p.rect(246, 200, 252, 220, "SHINE" if body in ("MIDNIGHT", "PLUM", "TEAL", "INK") else "INK", 2)
    for x, y in windows: p.glass(x, 98, y, 188, 12, 6)
    for x in doors:
        p.doors(x, 150, door, 70, 276, None, (92, 194), 40, 17); p.button(x+158, 126)
    x = (doors[0]+doors[1])/2+80; p.rect(x, 62, x+13, 78, "ORANGE", 2, 3); p.line(208, 283, end, 283, 6)
    for x in (560, end-820): _pod(p, x, 330, roof)
    if not diesel: _panto(p, end-280)
    p.bellows(end, 46, 40, 288)
    if T.FOLLOW:
        p.path(f"M{end+46},10 H3200 V292 H{end+46}Z", body, 9); p.rect(end+51, 15, 3200, 44, roof)
        if band: p.rect(end+51, 88, 3200, 200, band)
        for i in range(3): p.glass(end+110+i*200, 98, end+260+i*200, 188, 12, 6)
    return "".join(p.o)

def class360():
    def paint(p): p.path("M520,44 H590 L495,280 H425Z", "PALE"); p.rect(560, 248, 2100, 262, "PALE")
    return desiro_flat(2034, "PLUM", "PALE", "YELLOW", (390, 260, 1700), (610, 1330),
                       ((344, 440), (460, 580), (800, 940), (960, 1100), (1120, 1290), (1510, 1660), (1680, 1830), (1850, 1980)), paint, roof="STEEL")

def class185():
    return desiro_flat(2376, "ROOF", "MIDNIGHT", "YELLOW", (430, 260, 1990), (700, 1590),
                       ((560, 676), (896, 1040), (1060, 1204), (1224, 1368), (1388, 1552), (1784, 1930), (1950, 2096), (2116, 2262)),
                       lambda p: _tpe(p, 330), roof="STEEL", diesel=True)

# ---- Class 397: a Civity for long journeys ------------------------------------------------------------------------
CAB397 = ("M2403,10 L330,10 C262,11 222,28 194,62 L92,200 C66,232 56,256 56,284 V322 Q56,334 70,338 L92,344 H188 L216,292 H2403Z")
def class397():
    p = Pen(); p.rail(); p.path("M210,276 H2403 V302 H210Z", "INK")
    p.box(740, 960, 346, "panels"); p.box(976, 1220, 352, "louvre"); p.box(1236, 1480, 346, "panels"); p.box(1496, 1640, 340, "vent")
    p.bogie(330, 580); p.bogie(1850, 2100); p.path(CAB397, "ROOF", 12); p.clip(CAB397); _tpe(p, 560); p.path("M20,0 H520 C440,70 420,200 320,300 H20Z", "SKY")
    p.rect(240, 0, 2410, 40, "STEEL")
    p.path("M20,0 H300 C256,16 236,36 218,60 L130,190 C116,220 112,250 112,300 H20Z", "INK"); p.path("M20,262 H112 V304 H20Z", "YELLOW"); p.path("M20,304 H240 V350 H20Z", "STEEL")
    p.path("M262,30 C226,40 210,56 196,74 L122,184 H102 L184,66 C196,50 214,36 236,30Z", "SHINE"); p.unclip()
    p.path("M92,216 L136,200 L142,212 L116,234 L80,238Z", "WHITE", 5); p.line(58, 304, 206, 304, 4); p.path(CAB397, w=9)
    p.path("M282,96 Q286,88 296,88 H340 V182 H248 Q240,182 244,172Z", "GLASS", 6); p.path("M304,92 h15 l-30,86 h-15Z", "SHINE")
    _door1(p, 440, "MIDNIGHT")
    for a, b in ((880, 1030), (1066, 1216), (1252, 1402), (1438, 1588), (1624, 1774), (1810, 1960), (1996, 2130)): p.glass(a, 98, b, 188, 16, 6)
    _door1(p, 2210, "MIDNIGHT"); p.rect(1040, 60, 1053, 76, "ORANGE", 2, 3); p.line(216, 283, 2403, 283, 6)
    for x in (640, 1240): _pod(p, x, 340)
    _panto(p, 1900); p.bellows(2403, 44, 40, 286)
    if T.FOLLOW:
        p.path("M2447,10 H3100 V292 H2447Z", "ROOF", 9); p.rect(2452, 15, 3100, 40, "STEEL")
        for x in (2520, 2706, 2892): p.glass(x, 98, x+150, 188, 16, 6)
    return "".join(p.o)

# ---- Class 170 of CrossCountry ----------------------------------------------------------------------------------------
def class170():
    def paint(p):
        p.path("M270,60 H628 C588,151 508,234 390,277 H270Z", "UMBER"); _curve(p, "M632,60 C592,152 512,236 396,280", "ROSE", 13)
    return turbostar(body="ROOF", cab="UMBER", door="ROSE", front="YELLOW", detail="WHITE", paint=paint)

# ---- locomotives --------------------------------------------------------------------------------------------------------
def _bogie3(p, a, b, r=50):
    """A bogie with three axles."""
    m = (a+b)/2
    for x in (a, m, b): p.circ(x, 384-r, r, "INK"); p.circ(x, 384-r, r-13, "STEEL"); p.circ(x, 384-r, r-20, "INK")
    p.path(f"M{a-66},288 H{b+66} V318 H{b+30} L{b+10},332 H{a-10} L{a-30},318 H{a-66}Z", "STEEL", 6)
    for x in (a, m, b): p.path(f"M{x-22},310 H{x+22} L{x+18},346 Q{x},358 {x-18},346Z", "STEEL", 5); p.circ(x, 334, 9, "SHINE", 4)
    for x in ((a+m)/2, (m+b)/2): p.rect(x-26, 296, x+26, 314, "INK", 4)

def _buffers(p, end, beam="INK"):
    for s, x in ((1, 0), (-1, end)):
        q = sorted((x+s*28, x+s*58)); p.rect(q[0], 270, q[1], 304, beam, 2, 6); q = sorted((x+s*8, x+s*28)); p.rect(q[0], 278, q[1], 292, "STEEL", 2, 5)
        q = sorted((x, x+s*10)); p.rect(q[0], 262, q[1], 306, "ROOF", 4, 5)

def _grille(p, x0, y0, x1, y1, f="STEEL"):
    p.rect(x0, y0, x1, y1, f, 4, 6); n = int((y1-y0-10)//14)
    for i in range(1, n+1): y = y0+(y1-y0)*i/(n+1); p.line(x0+10, y, x1-10, y, 4)

def _coach(p, x, body, roof, door, low=None, line=None):
    """The start of a coach behind the engine."""
    if not T.FOLLOW: return
    p.link(x-50, x+30, 286); p.bogie(x+190, x+450); p.path(f"M{x+20},278 H{x+1500} V302 H{x+20}Z", "INK"); b = f"M{x},{30} Q{x},12 {x+18},12 H{x+1500} V292 H{x}Z"
    p.path(b, body, 10); p.clip(b); p.rect(x-5, 0, x+1500, 46, roof)
    if low: p.rect(x-5, 210, x+1500, 292, low)
    if line: p.rect(x-5, 204, x+1500, 212, line)
    p.unclip(); p.path(b, w=9); _door1(p, x+40, door, 84)
    for i in range(5): p.glass(x+190+i*190, 98, x+330+i*190, 184, 12, 6)

E91 = "M1950,24 L440,24 C392,26 352,42 318,70 L128,222 Q74,246 62,276 V324 Q62,336 76,340 H178 L206,298 H1950Z"
def class91():
    p = Pen(); p.rail(); p.path("M206,290 H1950 V312 H206Z", "INK"); p.box(800, 1010, 356, "panels"); p.box(1026, 1230, 350, "louvre")
    p.bogie(430, 765, 50); p.bogie(1370, 1705, 50); _coach(p, 1992, "PALE", "UMBER", "PALE", "ROOF", "RED")
    p.path(E91, "UMBER", 12); p.clip(E91)
    p.path("M20,214 H1960 V350 H20Z", "WHITE"); p.path("M20,234 H1960 V256 H20Z", "RED"); p.rect(300, 0, 1960, 56, "BAND")
    p.path("M20,214 H140 L330,64 L20,60Z", "INK"); p.path("M20,214 H190 C206,250 204,280 190,306 H20Z", "YELLOW"); p.path("M20,306 H230 V350 H20Z", "BAND")
    p.path("M292,92 L330,62 C352,48 376,40 404,36 L238,196 H168Z", "GLASS"); p.path("M330,72 L364,50 L214,196 H190Z", "SHINE"); p.unclip()
    _curve(p, "M190,214 C206,250 204,280 190,306", "INK", 4); p.path("M96,236 L164,226 L170,242 L150,258 L88,260Z", "INK", 4); p.circ(114, 247, 8, "WHITE"); p.circ(144, 243, 8, "WHITE")
    p.path(E91, w=9); p.path("M392,92 H452 V172 H338Z", "GLASS", 6); p.path("M414,96 h16 l-34,72 h-16Z", "SHINE")
    p.rect(490, 74, 566, 290, "UMBER", 4, 5); p.glass(508, 94, 548, 164, 4, 5); p.line(480, 190, 480, 270, 5, "ROOF"); p.line(576, 190, 576, 270, 5, "ROOF")
    for x in (640, 760, 880, 1000): _grille(p, x, 74, x+104, 176)
    for x in (1180, 1420, 1660): p.line(x, 60, x, 290, 4)
    p.line(206, 292, 1950, 292, 6); p.path("M560,20 L572,4 H1080 L1092,20Z", "STEEL", 6); _panto(p, 1500, 14)
    p.rect(1950, 268, 1980, 290, "STEEL", 2, 5); return "".join(p.o)

def twin_cab(end, front, low=292, top=26):
    """Outline of an engine with a cab at each end. front: (x at the roof, x at the waist, x at the bottom)."""
    a, b, c = front; return (f"M{a+34},{top} H{end-a-34} Q{end-a-8},{top} {end-a},{top+26} L{end-b},180 L{end-c},{low-20} V{low+12} H{c} V{low-20} L{b},180 L{a},{top+26} Q{a+8},{top} {a+34},{top}Z")

def class92():
    end = 2136; B = twin_cab(end, (128, 72, 60)); p = Pen(); p.rail(); p.path(f"M90,288 H{end-90} V312 H90Z", "INK")
    p.box(850, 1286, 356, "panels"); _bogie3(p, 290, 710); _bogie3(p, 1426, 1846); _buffers(p, end); _coach(p, end+24, "TEAL", "TEAL", "PALE")
    p.path(B, "TEAL", 12); p.clip(B); p.rect(0, 0, end, 58, "STEEL")
    for m in (0, 1):
        t = (lambda x: end-x) if m else (lambda x: x)
        p.path(f"M{t(40)},60 H{t(214)} L{t(150)},176 H{t(40)}Z", "INK"); p.path(f"M{t(40)},188 H{t(118)} V268 H{t(40)}Z", "YELLOW")
    p.unclip(); p.path(B, w=9)
    p.path("M150,70 H196 L138,166 H98Z", "GLASS"); p.path("M170,70 h14 l-56,96 h-14Z", "SHINE"); p.circ(94, 222, 9, "WHITE", 4)
    for m in (0, 1):
        t = (lambda x: end-x) if m else (lambda x: x); q = lambda a, b: sorted((t(a), t(b)))
        a, b = q(232, 292); p.glass(a, 86, b, 160, 6, 6); a, b = q(322, 396); p.rect(a, 74, b, 286, "TEAL", 4, 5); a, b = q(338, 380); p.glass(a, 92, b, 156, 4, 5)
        for x in (312, 406): p.line(t(x), 180, t(x), 270, 5, "ROOF")
    for x in (470, 640, 1356, 1526): _grille(p, x, 72, x+140, 140)
    p.line(810, 60, 810, 288, 4); p.line(end-810, 60, end-810, 288, 4)
    p.line(70, 290, end-70, 290, 6); p.path("M720,24 L734,6 H1400 L1414,24Z", "STEEL", 6); _panto(p, 470, 18); _panto(p, 1600, 18)
    return "".join(p.o)

def class73():
    end = 1636; B = twin_cab(end, (82, 66, 60), top=34); p = Pen(); p.rail(); p.path(f"M90,288 H{end-90} V312 H90Z", "INK")
    p.box(690, 946, 352, "panels"); p.bogie(276, 544, 50); p.bogie(1092, 1360, 50); _buffers(p, end); _coach(p, end+24, "TEAL", "TEAL", "PALE")
    for x in (410, 1226): p.rect(x-60, 352, x+60, 366, "UMBER", 3, 5)                                          # shoes for the third rail
    p.path(B, "TEAL", 12); p.clip(B); p.rect(0, 0, end, 64, "STEEL")
    for m in (0, 1):
        t = (lambda x: end-x) if m else (lambda x: x)
        p.path(f"M{t(40)},176 H{t(120)} V276 H{t(40)}Z", "YELLOW"); p.path(f"M{t(40)},76 H{t(104)} V168 H{t(40)}Z", "INK")
    p.unclip(); p.path(B, w=9); p.path("M88,88 H98 V156 H78Z", "GLASS"); p.circ(80, 226, 9, "WHITE", 4)
    for m in (0, 1):
        t = (lambda x: end-x) if m else (lambda x: x); q = lambda a, b: sorted((t(a), t(b)))
        a, b = q(128, 200); p.glass(a, 86, b, 160, 6, 6); a, b = q(226, 300); p.rect(a, 76, b, 286, "TEAL", 4, 5); a, b = q(242, 284); p.glass(a, 92, b, 156, 4, 5)
        for x in (216, 310): p.line(t(x), 176, t(x), 270, 5, "ROOF")
    for x in (360, 500, 640): _grille(p, x, 82, x+116, 156)
    p.glass(800, 86, 880, 156, 6, 6); _grille(p, 930, 82, 1090, 210); p.glass(1130, 86, 1210, 156, 6, 6)
    p.line(70, 290, end-70, 290, 6); p.line(780, 66, 780, 288, 4)
    p.path("M500,30 L512,16 H760 L772,30Z", "STEEL", 6); p.circ(980, 30, 1, "STEEL"); p.path("M900,30 L912,12 H1130 L1142,30Z", "STEEL", 6)
    return "".join(p.o)

def class57():
    end = 1938; B = twin_cab(end, (112, 70, 60)); p = Pen(); p.rail(); p.path(f"M90,288 H{end-90} V312 H90Z", "INK")
    p.box(800, 1138, 360); p.line(810, 322, 1128, 322, 4); _bogie3(p, 250, 660, 52); _bogie3(p, 1278, 1688, 52); _buffers(p, end); _coach(p, end+24, "FOREST", "GREEN", "SHINE", line="ROOF")
    p.path(B, "FOREST", 12); p.clip(B); p.rect(0, 0, end, 56, "GREEN"); p.rect(130, 262, end-130, 272, "ROOF")
    for m in (0, 1):
        t = (lambda x: end-x) if m else (lambda x: x)
        p.path(f"M{t(40)},172 H{t(128)} V278 H{t(40)}Z", "YELLOW"); p.path(f"M{t(40)},62 H{t(176)} L{t(126)},166 H{t(40)}Z", "INK")
    p.unclip(); p.path(B, w=9); p.path("M128,74 H160 L116,156 H88Z", "GLASS"); p.path("M146,74 h10 l-44,82 h-12Z", "SHINE")
    p.circ(88, 236, 9, "WHITE", 4)
    for m in (0, 1):
        t = (lambda x: end-x) if m else (lambda x: x); q = lambda a, b: sorted((t(a), t(b)))
        a, b = q(188, 262); p.glass(a, 84, b, 160, 6, 6); a, b = q(290, 366); p.rect(a, 72, b, 286, "FOREST", 4, 5); a, b = q(306, 350); p.glass(a, 90, b, 156, 4, 5)
        for x in (280, 376): p.line(t(x), 176, t(x), 256, 5, "ROOF")
    _grille(p, 440, 74, 640, 210); p.glass(720, 92, 806, 156, 8, 6); p.glass(1000, 92, 1086, 156, 8, 6); _grille(p, 1240, 74, 1360, 150)
    for x in (680, 1160): p.line(x, 58, x, 262, 4)
    p.line(70, 290, end-70, 290, 6)
    for x in (560, 760, 960): p.circ(x, 24, 1, "STEEL"); p.path(f"M{x},22 L{x+10},8 H{x+140} L{x+150},22Z", "STEEL", 6)
    return "".join(p.o)

# ---- small toy trains, 108 x 44 -------------------------------------------------------------------------------------------------
LONG = f"M97,{Y0} H56 Q44,{Y0} 35,10 L24,20 Q17,25 17,30 L20,{Y1} H97Z"
def toy_fast(p, body, door, nose=None, roof="BAND", rear=None, line=None, low=None, win="INK"):
    fast(p, LONG, "M52,0 L42,7 L29,21 H16 V0Z", body, roof, low, [("M10,21 H30 Q34,27 31,34 H10Z", nose)] if nose else [], door, rear, "WHITE", line)
    if win == "INK": _window(p, 77, 93)
    else: p.rect(77, WT, 93, WB, win, 1)
def _stripes(p): return [(f"M{a},{Y0} H{b} L{b-10},{Y1} H{a-10}Z", i) for i, a, b in (("MIDNIGHT", 48, 62), ("ROSE", 82, 86), ("BLUE", 86, 91))]
def toy_tpe(p, nose=None): toy_fast(p, "WHITE", "MIDNIGHT", nose, rear=_stripes(p))

def toy_flat(p, body, door, line=None, rear=None, win="INK"):
    d = f"M87,{Y0} H38 Q30,{Y0} 28,8 L23,24 V{Y1} H87Z"
    p.clip(d); p.rect(20, Y0, 107, Y1, body)
    for q, ink in rear or []: p.path(q, ink)
    p.rect(34, Y0, 107, 6, "BAND"); p.path("M20,0 H36 L28,20 H20Z", "INK"); p.path("M20,20 H29 Q31,26 28,33 H20Z", "YELLOW")
    if line: p.rect(32, 26, 107, 28, line)
    p.rect(35, WT, 41, WB, win, 1); _door(p, 46, door, 7); p.rect(68, WT, 82, WB, win, 1); p.unclip(); p.path(d, w=2)

def toy_engine(p, body, front, wedge=False, line=None, low=None, roof="BAND"):
    d = f"M87,{Y0+2} H48 L26,22 Q22,25 22,28 V{Y1} H87Z" if wedge else f"M85,{Y0+2} H30 L24,20 V{Y1} H87 V20Z"
    p.clip(d); p.rect(20, 0, 107, Y1, body); p.rect(20, 0, 107, 8, roof)
    if low: p.rect(20, 24, 107, Y1, low)
    if line: p.rect(20, 25, 107, 28, line)
    p.path("M20,0 H52 L30,21 H20Z" if wedge else "M20,8 H31 L28,20 H20Z", "INK"); p.path(f"M20,21 H31 V{Y1} H20Z", front)
    p.unclip(); p.path(d, w=2); p.rect(44 if wedge else 34, WT, 51 if wedge else 41, WB, "WHITE", 1)
    for x in (58, 63, 68, 73): p.line(x, 12, x, 21, 2, "WHITE")

HIT = ((1.40, 62), (1.06, 88), 0, 2642)
VOY = ((1.42, 62), (1.10, 88), 0, 2431)
TRAINS = {   # folder: (function, title, background, title ink, portrait (scale, x), landscape (scale, x), cut-out x0, x1)
    "class91-lner":        (class91, "York", "PASTEL", "INK", (1.42, 62), (1.10, 88), 0, 1984),
    "class807-avanti":     (class807, "Liverpool", "WHITE", "MIDNIGHT", *HIT),
    "class222-emr":        (class222_emr, "Sheffield", "PASTEL", "PLUM", *VOY),
    "class222-lumo":       (class222_lumo, "Stirling", "CREAM", "INK", *VOY),
    "class803-lumo":       (class803, "Edinburgh", "WHITE", "BLUE", *HIT),
    "class802-hull-trains": (class802_hull, "Hull", "ROSE", "WHITE", *HIT),
    "class802-transpennine": (class802_tpe, "Newcastle", "NAVY", "WHITE", *HIT),
    "class810-emr":        (class810, "Nottingham", "IVORY", "INK", (1.40, 62), (1.08, 88), 0, 2442),
    "class360-emr":        (class360, "Corby", "CREAM", "WHITE", (1.46, 62), (1.18, 88), 0, 2082),
    "class185-transpennine": (class185, "Scarborough", "BLUE", "WHITE", (1.45, 62), (1.10, 88), 0, 2424),
    "class397-transpennine": (class397, "Carlisle", "GREEN", "WHITE", (1.42, 62), (1.08, 88), 0, 2449),
    "class220-crosscountry": (class220, "Plymouth", "LEAF", "INK", *VOY),
    "class221-grand-central": (class221_gc, "Bradford", "CREAM", "INK", *VOY),
    "class180-grand-central": (class180, "Sunderland", "YELLOW", "INK", (1.40, 62), (1.10, 88), 0, 2417),
    "class170-crosscountry": (class170, "Stansted", "CREAM", "INK", (1.45, 62), (1.08, 90), *TURBO_CUT),
    "class92-caledonian-sleeper": (class92, "Glasgow", "ROOF", "TEAL", (1.40, 84), (1.02, 88), -6, 2142),
    "class73-caledonian-sleeper": (class73, "Fort William", "PASTEL", "WHITE", (1.42, 84), (1.12, 88), -6, 1642),
    "class57-night-riviera": (class57, "Penzance", "YELLOW", "FOREST", (1.40, 84), (1.06, 88), -6, 1944),
}
END = (22, 87)
_xc = [("M34,0 H74 Q66,20 46,34 H30Z", "UMBER")]
TOYS = {
    "class91-lner":        (lambda p: toy_engine(p, "UMBER", "YELLOW", True, "RED", "WHITE"), *END),
    "class807-avanti":     (avanti805, *FAST),
    "class222-emr":        (lambda p: toy_fast(p, "PLUM", "WHITE", "YELLOW", win="WHITE", rear=[(f"M46,{Y0} H54 L46,{Y1} H38Z", "WHITE")]), *FAST),
    "class222-lumo":       (lambda p: toy_fast(p, "BLUE", "WHITE", "YELLOW", win="WHITE"), *FAST),
    "class803-lumo":       (lambda p: toy_fast(p, "BLUE", "WHITE", win="WHITE"), *FAST),
    "class802-hull-trains": (lambda p: toy_fast(p, "MIDNIGHT", "WHITE", "STEEL", low="ROSE", win="WHITE"), *FAST),
    "class802-transpennine": (toy_tpe, *FAST),
    "class810-emr":        (lambda p: toy_fast(p, "PLUM", "WHITE", win="WHITE", rear=[(f"M46,{Y0} H54 L46,{Y1} H38Z", "WHITE")], line="WHITE"), *FAST),
    "class360-emr":        (lambda p: toy_flat(p, "PLUM", "WHITE", "WHITE", win="WHITE"), *END),
    "class185-transpennine": (lambda p: toy_flat(p, "WHITE", "MIDNIGHT", rear=[("M42,0 H46 L38,34 H34Z", "MIDNIGHT"), ("M68,0 H73 L65,34 H60Z", "ROSE")]), *END),
    "class397-transpennine": (lambda p: toy_fast(p, "WHITE", "MIDNIGHT", "YELLOW", rear=_stripes(p)+[(f"M20,{Y0} H50 L38,{Y1} H20Z", "SKY")]), *FAST),
    "class220-crosscountry": (lambda p: toy_fast(p, "WHITE", "ROSE", "YELLOW", rear=_xc), *FAST),
    "class221-grand-central": (lambda p: toy_fast(p, "BAND", "ORANGE", "ORANGE", low="ORANGE", win="WHITE"), *FAST),
    "class180-grand-central": (lambda p: toy_fast(p, "BAND", "ORANGE", line="ORANGE", low="ORANGE", win="WHITE"), *FAST),
    "class170-crosscountry": (lambda p: toy_flat(p, "WHITE", "ROSE", rear=_xc), *END),
    "class92-caledonian-sleeper": (lambda p: toy_engine(p, "TEAL", "YELLOW"), *END),
    "class73-caledonian-sleeper": (lambda p: toy_engine(p, "TEAL", "YELLOW", line="WHITE"), *END),
    "class57-night-riviera": (lambda p: toy_engine(p, "GREEN", "YELLOW", line="WHITE"), *END),
}
