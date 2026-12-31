"""Batch 10: freight locomotives and work trains of Great Britain. They are never in a timetable, so they have no class."""
import trains as T
from more_trains import _panto
from trainart import Pen

# ---- parts that these trains share ---------------------------------------------------------------
def wheels3(p, m, h, r=53):
    """Bogie with three axles: the middle at m, the other axles h before and after it."""
    c = 384-r; a, b = m-h, m+h
    for x in (a, m, b): p.circ(x, c, r, "INK"); p.circ(x, c, r-12, "STEEL"); p.circ(x, c, r-19, "INK")
    p.path(f"M{a-66},284 H{b+66} V312 H{b+30} L{b+18},322 H{a-18} L{a-30},312 H{a-66}Z", "STEEL", 6)
    for x in (a, m, b): p.path(f"M{x-22},308 H{x+22} L{x+17},346 Q{x},357 {x-17},346Z", "STEEL", 5); p.circ(x, 332, 9, "SHINE", 4)
    for x in ((a+m)/2, (m+b)/2):
        for q in (-16, 0, 16): p.line(x+q, 290, x+q, 314, 5)

def wheels2(p, m, h, r=55):
    """Bogie of a fast locomotive with two axles."""
    c = 384-r; a, b = m-h, m+h
    for x in (a, b): p.circ(x, c, r, "INK"); p.circ(x, c, r-12, "STEEL"); p.circ(x, c, r-19, "INK")
    p.path(f"M{a-70},286 H{b+70} V310 H{b+30} L{b+14},322 H{b-50} L{b-72},342 H{a+72} L{a+50},322 H{a-14} L{a-30},310 H{a-70}Z", "STEEL", 6)
    for x in (a, b): p.path(f"M{x-22},306 H{x+22} L{x+17},344 Q{x},355 {x-17},344Z", "STEEL", 5); p.circ(x, 330, 9, "SHINE", 4)
    for q in (-20, 0, 20): p.line(m+q, 292, m+q, 332, 6)

def buffers(p, x, back=False, y=290, ink="ROOF"):
    """Side buffer. The head is at x."""
    s = -1 if back else 1
    p.rect(min(x-12*s, x+12*s), y+10, max(x-12*s, x+12*s), y+20, "INK", 3)      # the coupling: it meets the next one
    p.rect(min(x+8*s, x+44*s), y-8, max(x+8*s, x+44*s), y+8, "STEEL", 2, 5); p.rect(min(x, x+10*s), y-22, max(x, x+10*s), y+22, ink, 4, 6)

def slats(p, x0, y0, x1, y1, f="STEEL", step=13, w=4, r=3):
    """Air grille with horizontal slats."""
    p.rect(x0, y0, x1, y1, f, r, 5); y = y0+step
    while y < y1-5: p.line(x0+7, y, x1-7, y, w); y += step

def bars(p, x0, y0, x1, y1, f="STEEL", step=14, w=4):
    p.rect(x0, y0, x1, y1, f, 3, 5); x = x0+step
    while x < x1-5: p.line(x, y0+7, x, y1-7, w); x += step

def cab_door(p, x, f, y0=70, y1=272, w=62):
    p.rect(x, y0, x+w, y1, f, 4, 5); p.glass(x+12, y0+18, x+w-12, y0+78, 4, 5); p.line(x+w-13, y0+104, x+w-13, y0+126, 5)
    for a in (x-11, x+w+11): p.line(a, 150, a, 262, 4, "WHITE")

def lamp(p, x, y): p.rect(x, y, x+20, y+26, "INK", 4, 4); p.circ(x+9, y+9, 5, "WHITE"); p.circ(x+9, y+19, 3.6, "RED")

def tank(p, x0, x1, y1=356): p.path(f"M{x0},276 H{x1} V{y1-26} L{x1-22},{y1} H{x0+22} L{x0},{y1-26}Z", "STEEL", 7); p.line(x0+6, 300, x1-6, 300, 4)

def box(p, x0, x1, f, y0=20, y1=262):
    """A freight container, 6 or 12 metres long."""
    p.rect(x0, y0, x1, y1, f, 3, 8); x = x0+26
    while x < x1-18: p.line(x, y0+20, x, y1-20, 4); x += 24
    for x in (x0, x1):
        for y in (y0, y1): p.rect(x-8, y-8, x+8, y+8, "STEEL", 2, 4)

# The colours of large shipping companies (colours only, no names or logos): the box, then its band.
LINES = {"maersk": ("PASTEL", "WHITE"), "evergreen": ("GREEN", "WHITE"), "hapag-lloyd": ("ORANGE", "NAVY"), "msc": ("CREAM", "INK"),
         "cma-cgm": ("MIDNIGHT", "RED"), "one": ("ROSE", "WHITE")}

def flat(p, x, n=1920):
    """Flat container wagon."""
    buffers(p, x-44, y=290); p.bogie(x+170, x+350, 46); p.bogie(x+n-350, x+n-170, 46)
    p.path(f"M{x},268 H{x+n} V292 H{x+n-430} L{x+n-520},318 H{x+520} L{x+430},292 H{x}Z", "BAND", 7)

WAGON = 1300                                 # a wagon for one 40-foot (12 metre) container
PITCH = WAGON + 66                           # from the start of one wagon to the start of the next

def boxes(p, x, a, b):
    """The next two wagons, with one container on each."""
    if not T.FOLLOW: return
    for i, name in enumerate((a, b)):
        f, band = LINES[name]; w = x+i*PITCH; flat(p, w, WAGON); box(p, w+40, w+WAGON-40, f); p.rect(w+58, 172, w+WAGON-58, 220, band, 2, 4); p.rect(w+WAGON, 262, w+WAGON+80, 280, "BAND")

def stones(p, x0, x1, y, top):
    """A heap of stones between x0 and x1."""
    n = max(2, round((x1-x0)/150)); w = (x1-x0)/n; d = f"M{x0},{y} "
    for i in range(n): d += f"L{x0+w*i+w*.28:.0f},{top+14} Q{x0+w*(i+.5):.0f},{top-10} {x0+w*(i+1)-w*.28:.0f},{top+12} L{x0+w*(i+1):.0f},{top+(34 if i < n-1 else y-top)} "
    p.path(d+f"V{y}Z", "SHINE", 7)
    for i in range(int((x1-x0)/46)):
        x = x0+34+i*46; q = top+22+(i*29) % 26
        if x < x1-30: p.path(f"M{x},{q+10} l7,-10 l12,2 l5,10 l-10,6Z", "ROOF", 3)

# ---- Class 66 --------------------------------------------------------------------------------
B66 = "M44,276 V206 L62,192 L112,64 Q118,46 136,42 L176,34 H330 L356,-4 H1812 L1838,34 H2000 Q2020,36 2028,54 L2082,192 L2100,206 V276Z"
def loco66(p, x=0, body="NAVY", cab="ORANGE", low="ORANGE", roof="BAND", flash=True, nose="YELLOW"):
    """The Class 66: a high roof like a shed, and a cab at each end."""
    g = len(p.o)
    wheels3(p, 418, 202); wheels3(p, 1726, 202); tank(p, 770, 1374); buffers(p, 0); buffers(p, 2144, True)
    p.path("M44,262 H2100 V296 H2050 L2040,284 H104 L94,322 H52 L44,300Z", "BAND", 7)
    p.path(B66, body, 12); p.clip(B66)
    p.path("M322,60 L340,-10 H1828 L1846,60Z", roof); p.rect(100, 20, 330, 60, roof); p.rect(1838, 20, 2060, 60, roof)
    if flash: p.path("M20,60 H470 L330,280 H20Z", cab); p.path("M2130,60 H1690 L1830,280 H2130Z", cab)
    p.rect(20, 246, 2130, 280, low)
    p.path("M20,30 H128 L74,196 V280 H20Z", nose); p.path("M2124,30 H2016 L2070,196 V280 H2124Z", nose); p.unclip()
    p.path("M66,186 L108,72 L142,72 L120,186Z", "INK", 4); p.path("M84,172 L114,88 L124,88 L100,172Z", "SHINE")             # windscreen from the side
    p.path("M2078,186 L2036,72 L2002,72 L2024,186Z", "INK", 4)
    p.line(330, 60, 1838, 60, 6); p.line(108, 60, 330, 60, 5); p.line(1838, 60, 2034, 60, 5)
    p.path(B66, w=9)
    for a, d in ((158, 246), (1924, 1836)): p.glass(a, 84, a+62, 150, 5, 6); cab_door(p, d, cab if flash else body, 72)
    slats(p, 1480, 78, 1790, 226, "STEEL", 15)                                                                          # radiator
    for a in range(380, 1440, 212): p.rect(a, 82, a+190, 234, body, 3, 4); p.rect(a+16, 98, a+76, 128, "STEEL", 2, 4)
    for a in (470, 900, 1130): p.rect(a, 8, a+130, 24, "STEEL", 3, 4)
    p.circ(1700, 24, 12, "STEEL", 4); p.circ(1600, 24, 12, "STEEL", 4)
    lamp(p, 52, 216)
    if x: s = "".join(p.o[g:]); del p.o[g:]; p.o.append(f'<g transform="translate({x},0)">{s}</g>')

def hopper(p, x):
    """Open wagon full of stone."""
    p.link(x-100, x+30, 280); buffers(p, x-44); p.bogie(x+130, x+310); p.bogie(x+1010, x+1190); stones(p, x+40, x+1280, 90, 34)
    p.path(f"M{x},64 H{x+1320} L{x+1290},250 H{x+30}Z", "ROOF", 9); p.path(f"M{x+20},250 H{x+1300} V288 H{x+20}Z", "BAND", 7)
    for a in range(x+110, x+1300, 122): p.rect(a-9, 78, a+9, 246, "PALE", 2, 5)
    p.rect(x-8, 56, x+1328, 78, "YELLOW", 3, 7)

def class66():
    p = Pen(); p.rail(); loco66(p)
    if T.FOLLOW: hopper(p, 2200); hopper(p, 3580)
    return "".join(p.o)

# ---- Class 70: a low nose, a narrow body with a footway outside, and a large radiator ----------------------
def class70():
    p = Pen(); p.rail()
    wheels3(p, 430, 205); wheels3(p, 1740, 205); tank(p, 790, 1380); buffers(p, 0); buffers(p, 2171, True)
    p.path("M40,250 H2131 V292 H2090 L2076,322 H2040 L2030,292 H150 L136,328 H56 L40,300Z", "BAND", 8)
    back = "M1960,262 V70 Q1962,40 1990,36 H2050 L2112,150 V262Z"                                                        # the cab at the other end
    p.path(back, "YELLOW", 10); p.path("M2052,58 L2098,146 H2060 L2034,58Z", "INK", 5); p.glass(1976, 78, 2024, 146, 4, 5)
    hood = "M470,262 V28 L500,4 H1960 V262Z"
    p.path(hood, "GREEN", 11); p.clip(hood); p.rect(460, 0, 1970, 34, "STEEL"); p.path("M470,280 L640,28 H760 L590,280Z", "YELLOW"); p.unclip(); p.path(hood, w=9)
    p.line(478, 34, 1956, 34, 5)
    rad = "M1500,60 L1524,-20 H1900 L1926,60 V150 H1500Z"
    p.path(rad, "STEEL", 9); 
    for y in range(-2, 140, 17): p.line(1526, y, 1900, y, 4.5)
    for a in range(800, 1480, 172): p.rect(a, 60, a+152, 236, "GREEN", 3, 4); p.line(a+76, 66, a+76, 230, 3.5); p.rect(a+18, 78, a+58, 104, "STEEL", 2, 3)
    p.rect(1540, 174, 1690, 240, "GREEN", 3, 4); p.rect(1720, 174, 1880, 240, "GREEN", 3, 4)
    p.rect(900, -14, 1120, 8, "STEEL", 4, 6); p.rect(1220, -10, 1340, 8, "STEEL", 4, 6)
    cab = "M44,268 V196 Q44,178 62,172 L112,150 L166,34 Q172,18 192,16 H452 Q470,18 470,36 V268Z"
    p.path(cab, "YELLOW", 12); p.clip(cab); p.rect(150, 0, 480, 38, "STEEL"); p.path("M390,38 H480 V280 H300Z", "GREEN"); p.unclip()
    p.path("M120,146 L166,46 H204 L180,146Z", "INK", 5); p.path("M138,134 L172,60 H183 L155,134Z", "SHINE")
    p.path(cab, w=9); p.line(62, 174, 180, 150, 5); p.glass(222, 62, 296, 140, 6, 6); cab_door(p, 330, "GREEN", 56, 262, 64)
    lamp(p, 60, 200)
    for a in range(560, 1941, 230): p.line(a, 190, a, 254, 5, "WHITE")                                                       # rail of the footway
    p.line(500, 190, 1940, 190, 5, "WHITE"); p.path("M500,190 Q486,190 486,206 V254"); p.line(486, 204, 486, 254, 5, "WHITE")
    boxes(p, 2230, "maersk", "hapag-lloyd"); return "".join(p.o)

# ---- Class 68 and 88 (two axles in a bogie), Class 99 (three) ------------------------------------------
def eurolight(end, paint, body, roof, wheels, sides, nose):
    """Smooth body of the Stadler family. end: the last x. paint(p): colours on the body."""
    p = Pen(); p.rail(); e = end-44
    b = (f"M50,300 L44,236 Q44,214 54,198 L122,54 Q136,24 172,18 L300,6 H{end-300} L{end-172},18 Q{end-136},24 {end-122},54 L{end-54},198 "
         f"Q{end-44},214 {end-44},236 L{end-50},300 H{end-170} L{end-190},276 H190 L170,300Z")
    wheels(p); buffers(p, 0); buffers(p, end, True)
    p.path("M66,296 H168 L150,336 H84Z", "BAND", 6); p.path(f"M{end-66},296 H{end-168} L{end-150},336 H{end-84}Z", "BAND", 6)
    p.path(b, body, 12); p.clip(b); paint(p); p.rect(150, -4, end-150, 34, roof)
    p.path("M30,300 V190 L60,186 L112,196 Q134,204 128,240 L116,310Z", nose); p.path(f"M{end-30},300 V190 L{end-60},186 L{end-112},196 Q{end-134},204 {end-128},240 L{end-116},310Z", nose); p.unclip()
    for s, o in ((1, 0), (-1, end)):                                                                                       # windscreen and lamp
        X = lambda v: o+s*v
        p.path(f"M{X(66)},184 L{X(126)},58 Q{X(134)},42 {X(152)},40 H{X(186)} L{X(140)},176 Q{X(136)},186 {X(124)},186Z", "INK", 4)
        p.path(f"M{X(90)},168 L{X(136)},66 H{X(149)} L{X(107)},168Z", "SHINE")
        p.path(f"M{X(56)},214 L{X(98)},208 L{X(92)},232 L{X(54)},238Z", "INK", 4); p.circ(X(74), 223, 7, "WHITE")
    p.line(170, 34, end-170, 34, 5); p.path(b, w=9)
    for a in (212, end-212-56): p.path(f"M{a},72 H{a+56} V142 H{a}Z", "INK", 5); p.rect(a+7, 79, a+49, 135, "GLASS", 3)
    for a in (300, end-300-62): cab_door(p, a, body, 60)
    sides(p); p.line(196, 276, end-196, 276, 6)
    return p

def _two(p): wheels2(p, 420, 140); wheels2(p, 1630, 140); tank(p, 700, 1350, 350)
def class68():
    def paint(p): p.path("M380,320 C620,250 760,120 800,0 H1000 C940,150 820,270 660,320Z", "SKY"); p.path("M700,320 C860,250 980,120 1020,0 H1080 C1040,150 920,270 790,320Z", "LEAF")
    def sides(p):
        slats(p, 1120, 56, 1330, 160, "STEEL", 15); slats(p, 1350, 56, 1560, 160, "STEEL", 15); slats(p, 420, 56, 560, 130, "STEEL", 15)
        for a in (900, 1120, 1340): p.rect(a, 180, a+200, 256, "MIDNIGHT", 3, 3.5)
        p.rect(760, -14, 960, 6, "STEEL", 4, 6); p.rect(1150, -8, 1520, 6, "STEEL", 4, 6)
    p = eurolight(2050, paint, "MIDNIGHT", "BAND", _two, sides, "YELLOW")
    boxes(p, 2110, "evergreen", "msc"); return "".join(p.o)

def class88():
    def paint(p):
        p.path("M20,320 V262 C700,262 1200,200 1560,0 H1760 C1400,240 900,320 400,320Z", "SKY"); p.path("M400,320 C1000,310 1500,220 1800,0 H1850 C1600,230 1200,310 800,320Z", "WHITE")
    def sides(p):
        slats(p, 420, 56, 640, 140, "STEEL", 15); slats(p, 670, 56, 890, 140, "STEEL", 15)
        p.rect(560, -8, 860, 6, "STEEL", 4, 6); _panto(p, 1440, 2)
        for a in (940, 1000, 1060): p.rect(a, -12, a+26, 6, "PALE", 4, 4)
        p.line(940, -14, 1380, -14, 5)
    p = eurolight(2050, paint, "NAVY", "BAND", _two, sides, "YELLOW")
    boxes(p, 2110, "one", "maersk"); return "".join(p.o)

def class99():
    def six(p): wheels3(p, 440, 196); wheels3(p, 1860, 196); tank(p, 800, 1500, 350)
    def paint(p): p.path("M20,320 V30 H420 L560,320Z", "ORANGE"); p.path("M2290,320 V30 H1880 L1740,320Z", "ORANGE"); p.path("M420,30 H470 L610,320 H560Z", "WHITE"); p.path("M1880,30 H1830 L1690,320 H1740Z", "WHITE")
    def sides(p):
        slats(p, 660, 56, 870, 160, "STEEL", 15); slats(p, 890, 56, 1100, 160, "STEEL", 15); slats(p, 1240, 56, 1420, 120, "STEEL", 15)
        p.rect(700, -10, 1080, 6, "STEEL", 4, 6); _panto(p, 520, 2); _panto(p, 1640, 2)
        for a in (1140, 1200, 1260): p.rect(a, -12, a+26, 6, "PALE", 4, 4)
        for a in (660, 890, 1240, 1440): p.rect(a, 182, a+190, 256, "BLUE", 3, 3.5)
    p = eurolight(2300, paint, "BLUE", "BAND", six, sides, "YELLOW")
    boxes(p, 2360, "msc", "one"); return "".join(p.o)

# ---- Class 92 -----------------------------------------------------------------------------------
B92 = "M44,284 V214 L56,196 L112,52 Q120,30 146,28 L230,12 H1906 L1990,28 Q2016,30 2024,52 L2080,196 L2092,214 V284Z"
def class92():
    p = Pen(); p.rail(); wheels3(p, 430, 215, 57); wheels3(p, 1706, 215, 57); p.box(780, 1010, 346, "panels"); p.box(1030, 1190, 346, "louvre"); p.box(1210, 1360, 346, "vent")
    buffers(p, 0); buffers(p, 2136, True); p.path("M50,280 H2086 V300 H2060 L2044,330 H1986 L1976,300 H160 L150,330 H92 L76,300 H50Z", "BAND", 7)
    p.path(B92, "ROOF", 12); p.clip(B92); p.rect(0, 160, 2140, 290, "STEEL"); p.rect(0, 0, 2140, 58, "NAVY")
    p.path("M20,290 V200 H70 L112,58 L128,0 H150 L150,58 L104,200 V290Z", "YELLOW"); p.path("M2116,290 V200 H2066 L2024,58 L2008,0 H1986 L1986,58 L2032,200 V290Z", "YELLOW"); p.unclip()
    p.path("M64,190 L110,68 H150 L120,190Z", "INK", 4); p.path("M84,176 L118,86 H130 L99,176Z", "SHINE"); p.path("M2072,190 L2026,68 H1986 L2016,190Z", "INK", 4)
    p.line(118, 58, 2018, 58, 5); p.line(110, 160, 2026, 160, 4); p.path(B92, w=9)
    for a, d in ((176, 258), (1898, 1816)): p.glass(a, 78, a+62, 146, 5, 6); cab_door(p, d, "ROOF", 68)
    for a in range(400, 1740, 168): slats(p, a, 76, a+146, 146, "STEEL", 14)
    for x in (560, 1500): _panto(p, x, 8)
    for a in (900, 960, 1020, 1200, 1260): p.rect(a, -8, a+26, 12, "PALE", 4, 4)
    p.line(690, -10, 1440, -10, 5); lamp(p, 54, 224)
    boxes(p, 2200, "cma-cgm", "maersk"); return "".join(p.o)

# ---- the leaf train: a wagon with water tanks, and its locomotive -------------------------------------------
def spray(p, x):
    """Strong water jets on the rail."""
    p.rect(x-16, 300, x+16, 326, "YELLOW", 3, 5)
    p.path(f"M{x-8},326 L{x-66},380 H{x+30} L{x+8},326Z", "WHITE", 4)
    for q in (-44, -20, 4): p.line(x-2, 334, x+q, 374, 4, "SKY")
    for q, y in ((-92, 366), (-108, 344), (-78, 348), (46, 366), (60, 350)): p.circ(x+q, y, 7, "WHITE", 3)

def leaf(p, x, y, f="ORANGE"): p.path(f"M{x-20},{y} Q{x-4},{y-22} {x+20},{y-8} Q{x+8},{y+16} {x-20},{y}Z", f, 3.5); p.line(x-27, y+4, x+8, y-6, 3)

def water_wagon(p, x):
    flat(p, x, 1980)
    for a, b in ((30, 520), (1460, 1950)):                                                                                 # water tanks in a frame
        p.rect(x+a, 48, x+b, 264, "SKY", 26, 9); p.rect(x+a+30, 78, x+b-30, 90, "WHITE", 6)
        for q in (a+4, (a+b)/2, b-4): p.rect(x+q-9, 40, x+q+9, 266, "YELLOW", 2, 5)
        p.rect(x+a-6, 34, x+b+6, 50, "YELLOW", 2, 6)
    p.rect(x+560, 24, x+1090, 264, "YELLOW", 6, 9)                                                                          # engine and pump
    slats(p, x+590, 60, x+760, 180, "STEEL", 15); p.rect(x+800, 56, x+920, 256, "YELLOW", 3, 5); p.line(x+902, 150, x+902, 176, 5)
    p.circ(x+1005, 120, 44, "STEEL", 6); p.circ(x+1005, 120, 14, "INK"); p.line(x+1005, 120, x+1030, 94, 5, "WHITE"); p.rect(x+650, 8, x+710, 24, "STEEL", 3, 5)
    p.rect(x+1130, 90, x+1420, 264, "ROOF", 8, 8); p.rect(x+1230, 70, x+1320, 92, "STEEL", 4, 6)                                 # sand and gel
    p.path(f"M{x+1090},220 H{x+1130} M{x+1420},220 H{x+1460} M{x+520},220 H{x+560}", w=9)
    spray(p, x+640); spray(p, x+1340)

def leaf_train():
    """The wagon comes first, because it does the work. The real train also has a locomotive in front of it."""
    p = Pen(); p.rail(); water_wagon(p, 50)
    for x, y, f in ((410, 374, "YELLOW"), (500, 370, "ORANGE"), (580, 352, "YELLOW"), (1230, 372, "ORANGE"), (1290, 344, "YELLOW")): leaf(p, x, y, f)
    if T.FOLLOW: p.link(1990, 2140, 290); loco66(p, 2090, body="RED", cab="RED", low="PALE", flash=False)
    return "".join(p.o)

# ---- New Measurement Train -------------------------------------------------------------------------
HST = "M1779,284 V14 H440 C360,14 320,24 276,56 L186,132 C130,160 80,196 58,238 Q48,262 54,290 L70,322 Q80,340 104,340 H196 L214,284Z"
def measuring_train():
    p = Pen(); p.rail(); wheels2(p, 380, 130, 51); wheels2(p, 1410, 130, 51); tank(p, 640, 1140, 350)
    p.path(HST, "YELLOW", 12); p.clip(HST); p.rect(420, 0, 1800, 28, "STEEL"); p.path("M214,262 H1800 V290 H190Z", "BAND"); p.path("M30,296 H214 V350 H30Z", "BAND"); p.unclip()
    p.path("M196,142 L284,70 C314,46 350,38 392,38 L372,96 L330,146 Q322,154 306,154 H214 Q190,154 196,142Z", "INK", 4)
    p.path("M232,136 L306,76 L334,64 L276,136Z", "SHINE")
    p.path(HST, w=9)
    p.path("M66,238 L118,200 L140,206 L126,240 L70,254Z", "INK", 5); p.circ(112, 224, 9, "WHITE", 3); p.path("M60,276 Q130,262 206,276", w=4)
    p.rect(420, 60, 490, 266, "YELLOW", 4, 5); p.glass(436, 78, 474, 144, 4, 5); p.line(476, 170, 476, 192, 5)
    p.line(400, 34, 1779, 34, 5)
    slats(p, 560, 64, 800, 176, "STEEL", 15); slats(p, 1380, 64, 1560, 176, "STEEL", 15); p.rect(1610, 60, 1690, 266, "YELLOW", 4, 5); p.glass(1628, 80, 1672, 146, 4, 5)
    for a in (850, 1110): p.rect(a, 70, a+220, 236, "YELLOW", 3, 4)
    p.path("M900,14 L914,-6 H1090 L1104,14Z", "STEEL", 6); p.rect(600, 2, 780, 14, "STEEL", 3, 5); p.rect(1400, 2, 1540, 14, "STEEL", 3, 5)
    p.path("M96,340 V356 H140 V340", "STEEL", 5)
    if T.FOLLOW:
        for x in (1819, 4159):
            p.rect(x-40, 60, x, 270, "STEEL", 2, 6); p.rect(x+40, 270, x+2260, 296, "INK"); p.bogie(x+190, x+450); p.box(x+800, x+1080, 340, "panels"); p.box(x+1110, x+1300, 340, "louvre")
            c = f"M{x},278 V60 Q{x+4},16 {x+60},14 H{x+2240} Q{x+2296},16 {x+2300},60 V278Z"
            p.path(c, "YELLOW", 12); p.clip(c); p.rect(x, 0, x+2300, 42, "STEEL"); p.rect(x, 256, x+2300, 280, "BAND"); p.unclip(); p.line(x, 42, x+2300, 42, 5); p.path(c, w=9)
            p.rect(x+36, 62, x+116, 268, "YELLOW", 4, 5); p.glass(x+54, 84, x+98, 160, 4, 5)
            for a in (190, 420, 1110, 1340): p.glass(x+a, 96, x+a+180, 176, 10, 6)
            p.path(f"M{x+700},14 L{x+716},-10 H{x+920} L{x+936},14Z", "STEEL", 6)
            for a in (730, 830, 930): p.circ(x+a, 136, 24, "INK", 5); p.circ(x+a, 136, 11, "SKY")                         # measuring cameras
    return "".join(p.o)

# ---- tamper -------------------------------------------------------------------------------------
def tines(p, x):
    """One tamping unit: strong arms and long fingers that go into the stones."""
    p.rect(x-62, 92, x+62, 196, "RED", 6, 7); p.circ(x, 142, 30, "STEEL", 6); p.circ(x, 142, 10, "SHINE", 4)
    for q in (-40, 40): p.rect(x+q-11, 60, x+q+11, 94, "ROOF", 2, 5); p.path(f"M{x+q-20},196 H{x+q+20} L{x+q*1.25+13},292 H{x+q*1.25-13}Z", "RED", 6)
    for q in (-62, -38, 38, 62): p.path(f"M{x+q-8},290 H{x+q+8} L{x+q*.8+6},392 H{x+q*.8-6}Z", "ROOF", 4.5)

def tamper():
    p = Pen(); p.rail()
    p.bogie(250, 430); p.bogie(1760, 1940); p.bogie(2660, 2840); buffers(p, 0)
    for x in (1010, 1190, 1370): tines(p, x)
    p.path("M44,232 H820 L900,64 H1520 L1600,232 H2120 V290 H1560 L1470,110 H950 L860,290 H44Z", "YELLOW", 9)                     # frame like a bridge
    p.circ(800, 336, 26, "INK"); p.circ(800, 336, 12, "STEEL"); p.line(800, 250, 800, 320, 10)                                      # measuring wheel
    cab = "M44,244 V150 L88,42 Q94,26 114,26 H480 V244Z"
    p.path(cab, "YELLOW", 12); p.path("M58,150 L98,52 H150 V150Z", "GLASS", 6); p.path("M82,138 L112,64 H124 L96,138Z", "SHINE")
    p.glass(170, 56, 262, 150, 5, 6); cab_door(p, 300, "YELLOW", 46, 238, 66); p.glass(392, 56, 462, 150, 5, 6); p.rect(84, 14, 494, 28, "STEEL", 4, 6)
    p.circ(66, 196, 11, "WHITE", 5); p.path("M250,14 V0 H280 V14", "ORANGE", 5)
    p.rect(500, 48, 850, 236, "YELLOW", 4, 9); slats(p, 524, 76, 680, 206, "STEEL", 15); p.rect(704, 70, 830, 220, "YELLOW", 3, 5); p.rect(560, 26, 610, 48, "STEEL", 3, 6)
    p.rect(1010, 34, 1410, 66, "STEEL", 4, 7)
    c2 = "M1616,238 V96 L1650,30 H2110 V238Z"
    p.path(c2, "YELLOW", 11); p.path("M1632,184 V104 L1662,46 H1720 V184Z", "GLASS", 6); p.path("M1656,170 V112 L1676,70 H1690 L1674,170Z", "SHINE")
    for a in (1744, 1850): p.glass(a, 52, a+86, 144, 5, 6)
    p.rect(1968, 52, 2084, 226, "YELLOW", 3, 5); slats(p, 1984, 70, 2068, 150, "STEEL", 15); p.rect(1640, 16, 2124, 32, "STEEL", 4, 6)
    p.path("M2120,258 H2990 V290 H2120Z", "YELLOW", 9); p.rect(2200, 120, 2470, 260, "ROOF", 5, 8)                                      # the last part, with a second driving cab
    for a in range(2234, 2460, 34): p.line(a, 136, a, 246, 4)
    p.path("M2280,290 H2420 L2400,350 H2300Z", "RED", 7); p.circ(2320, 352, 26, "INK"); p.circ(2380, 352, 26, "INK"); p.circ(2320, 352, 10, "STEEL"); p.circ(2380, 352, 10, "STEEL")
    c3 = "M2990,244 V150 L2946,42 Q2940,26 2920,26 H2540 V244Z"
    p.path(c3, "YELLOW", 12); p.path("M2976,150 L2936,52 H2884 V150Z", "GLASS", 6); p.glass(2770, 56, 2864, 150, 5, 6); cab_door(p, 2670, "YELLOW", 46, 238, 66); p.glass(2566, 56, 2646, 150, 5, 6)
    p.rect(2526, 14, 2950, 28, "STEEL", 4, 6); buffers(p, 3034, True)
    return "".join(p.o)

# ---- crane ---------------------------------------------------------------------------------------
def crane():
    p = Pen(); p.rail(-30)
    for m in (560, 1490): p.bogie(m-155, m-55, 42); p.bogie(m+55, m+155, 42)                                                        # 8 axles
    buffers(p, 325); buffers(p, 1725, True)
    p.path("M366,262 H1684 V300 H1290 L1250,326 H800 L760,300 H366Z", "YELLOW", 9)
    for a in (830, 1160):                                                                                                      # legs that hold it still
        p.rect(a, 268, a+60, 360, "STEEL", 3, 7); p.rect(a-26, 360, a+86, 380, "ROOF", 4, 6)
    p.rect(880, 226, 1170, 264, "STEEL", 6, 8)
    # upper part: cab, engine, weight
    p.path("M880,226 V104 H1560 V226Z", "YELLOW", 11); slats(p, 1080, 136, 1250, 212, "STEEL", 15)
    p.rect(1420, 44, 1700, 232, "BAND", 8, 9)                                                                                    # the weight at the rear
    for i in range(5): p.path(f"M{1436+i*52},222 l30,-32 h24 l-30,32Z", "YELLOW")
    for y in (90, 136, 180): p.line(1432, y, 1688, y, 4, "STEEL")
    p.path("M900,150 L770,116 L778,92 L930,124Z", "ROOF", 7)                                                                      # lifting cylinder
    # telescope arm
    p.path("M96,38 L520,40 V96 L96,78Z", "ROOF", 8); p.path("M400,32 L1330,28 V122 L400,104Z", "YELLOW", 10); p.line(430, 68, 1240, 74, 4); p.circ(1290, 74, 17, "STEEL", 6)
    p.path("M70,32 H130 V94 L100,106 L70,90Z", "YELLOW", 8); p.circ(98, 64, 17, "STEEL", 6)
    cab = "M700,240 V138 L742,92 H884 V240Z"
    p.path(cab, "YELLOW", 11); p.path("M714,198 V144 L748,106 H798 V198Z", "GLASS", 6); p.path("M734,186 V150 L758,120 H770 L750,186Z", "SHINE"); p.glass(816, 108, 868, 180, 4, 6)
    # hook with a piece of track
    for x in (88, 108): p.line(x, 96, x, 140, 5)
    p.path("M66,138 H130 V168 L116,182 H80 L66,168Z", "YELLOW", 7); p.path("M98,180 V198 Q124,204 118,222 Q104,242 80,226", w=11)
    for x in (-10, 206): p.line(98, 226, x, 284, 5)
    p.rect(-40, 284, 250, 298, "ROOF", 2, 6)
    for x in range(-22, 240, 44): p.rect(x, 298, x+26, 318, "PALE", 2, 5)
    return "".join(p.o)

# ---- snow plough ----------------------------------------------------------------------------------
def flake(p, x, y, r=13):
    for a, b in ((0, r), (r*.87, r*.5), (r*.87, -r*.5)): p.line(x-a, y-b, x+a, y+b, 5, "WHITE")

def snow_plough():
    p = Pen(); p.rail()
    X = 690
    wheels3(p, 420, 170, 50); buffers(p, X, True, ink="RED")
    p.path("M170,262 H650 V304 H170Z", "INK", 7); p.rect(596, 268, 654, 306, "RED", 3, 6)
    p.path("M200,262 L250,120 H380 L640,232 V262Z", "BAND", 10); p.line(262, 140, 376, 140, 4, "STEEL"); p.line(382, 142, 612, 242, 4, "STEEL")            # heavy box
    p.path("M224,232 H560", w=4); p.rect(420, 196, 470, 230, "STEEL", 3, 5); p.path("M300,120 V92 H340 V120", "STEEL", 5); p.circ(320, 84, 13, "WHITE", 5)
    p.path("M250,340 L196,290 L226,150", w=12)
    blade = "M20,372 Q96,344 104,250 Q108,150 60,74 Q170,92 262,60 Q236,150 238,240 Q240,330 262,372Z"                       # one half of the V
    p.path(blade, "YELLOW", 12); p.clip(blade); p.path("M0,352 H280 V380 H0Z", "STEEL"); p.unclip()
    p.path("M150,92 Q166,180 158,260 Q152,330 128,366", w=5); p.path("M204,82 Q206,180 204,260 Q204,330 206,366", w=5); p.path(blade, w=9)
    p.path("M-34,384 Q-30,340 14,346 Q24,306 60,330 Q92,326 90,356 Q112,362 108,384Z", "WHITE", 7)                                  # snow
    for x, y, r in ((-6, 300, 13), (34, 262, 11), (10, 214, 9), (52, 206, 7)): p.circ(x, y, r, "WHITE", 5)
    if T.FOLLOW: loco66(p, X+4); loco66(p, X+4+2150)
    return "".join(p.o)

# ---- ballast cleaner --------------------------------------------------------------------------------
def pebble(p, x, y, f="ROOF"): p.path(f"M{x-13},{y+5} l5,-14 l14,-2 l9,10 l-6,11 l-16,2Z", f, 4)

def belt(p, x0, y0, x1, y1, n=8):
    """Conveyor belt with stones."""
    for i in range(1, n): pebble(p, x0+(x1-x0)*i/n, y0+(y1-y0)*i/n-20, "ROOF" if i % 3 else "SHINE")
    p.line(x0, y0, x1, y1, 24); p.line(x0, y0, x1, y1, 11, "STEEL")
    for x, y in ((x0, y0), (x1, y1)): p.circ(x, y, 17, "STEEL", 6)

def ballast_cleaner():
    p = Pen(); p.rail(); buffers(p, 0)
    p.bogie(220, 400); p.bogie(2060, 2240); p.bogie(2480, 2660)
    # stones under the machine: old and brown on the left, clean on the right
    p.path("M900,384 L930,364 H1500 L1530,384Z", "INK")
    p.path("M44,238 H640 L700,150 H1500 L1560,238 H2800 V286 H1520 L1460,200 H740 L680,286 H44Z", "YELLOW", 10)
    cab = "M44,250 V150 L88,42 Q94,26 114,26 H520 V250Z"
    p.path(cab, "YELLOW", 12); p.path("M58,150 L98,52 H150 V150Z", "GLASS", 6); p.path("M82,138 L112,64 H124 L96,138Z", "SHINE")
    p.glass(170, 56, 270, 150, 5, 6); cab_door(p, 308, "YELLOW", 46, 244, 66); p.glass(404, 56, 500, 150, 5, 6); p.rect(84, 14, 534, 28, "STEEL", 4, 6); p.circ(66, 200, 11, "WHITE", 5)
    p.path("M250,14 V0 H280 V14", "ORANGE", 5)
    # the chain that digs: down, under the track, and up again
    p.line(1000, 60, 800, 368, 62); p.line(1000, 60, 800, 368, 46, "RED"); p.line(1130, 60, 1290, 368, 62); p.line(1130, 60, 1290, 368, 46, "RED")
    p.line(800, 372, 1290, 372, 30); p.line(806, 372, 1284, 372, 16, "SHINE")
    for i in range(8):
        for (a, b, c, d) in ((1000, 60, 800, 368), (1130, 60, 1290, 368)):
            t = (i+.5)/8; x, y = a+(c-a)*t, b+(d-b)*t; p.path(f"M{x-22:.0f},{y+7:.0f} L{x:.0f},{y-11:.0f} L{x+22:.0f},{y+7:.0f}Z", "ROOF", 4)
    p.rect(950, 6, 1180, 96, "YELLOW", 14, 10); p.circ(1065, 50, 30, "STEEL", 6); p.circ(1065, 50, 10, "SHINE", 4)
    # the box that shakes the stones
    p.path("M1400,30 H1980 L1930,214 H1450Z", "ORANGE", 11)
    for y, a, b in ((78, 1424, 1956), (126, 1438, 1944), (174, 1450, 1930)): p.line(a, y, b, y, 5)
    for i in range(11): pebble(p, 1470+i*43, 62+(i % 2)*48, "ROOF" if i % 2 else "SHINE")
    for x in (1470, 1900): p.rect(x-14, 214, x+14, 244, "STEEL", 2, 5)
    belt(p, 1190, 104, 1410, 20, 5); belt(p, 1560, 262, 1330, 338, 5)
    p.rect(560, 60, 730, 236, "YELLOW", 4, 9); slats(p, 580, 86, 710, 206, "STEEL", 15); p.rect(620, 38, 666, 60, "STEEL", 3, 6)
    p.rect(2020, 66, 2330, 240, "YELLOW", 4, 9); slats(p, 2044, 92, 2170, 212, "STEEL", 15); p.rect(2196, 88, 2310, 226, "YELLOW", 3, 5); p.rect(2080, 44, 2130, 66, "STEEL", 3, 6)
    belt(p, 1960, 150, 2010, 20, 2); belt(p, 2010, 20, 2860, 6, 12)
    for x in (2420, 2660): p.line(x, 240, x, 34, 12); p.line(x, 240, x, 34, 4, "SHINE")
    if T.FOLLOW:                                                                                                                # wagons that carry the old stones away
        for x in (2880, 4180):
            p.link(x-110, x+20, 274); buffers(p, x-44); p.bogie(x+130, x+310); p.bogie(x+900, x+1080); stones(p, x+30, x+1180, 100, 50)
            p.path(f"M{x},70 H{x+1210} V250 H{x}Z", "YELLOW", 10); p.rect(x+10, 250, x+1200, 288, "BAND", 0, 7)
            for a in range(x+121, x+1200, 121): p.line(a, 84, a, 240, 5)
    return "".join(p.o)

# folder: (function, title, background, title ink, portrait (scale, x), landscape (scale, x), cut-out x0, x1)
P, L = (1.38, 62), (0.74, 90)
TRAINS = {
    "freight-class66":  (class66, "Peterborough", "GREEN", "WHITE", P, L, -14, 2158),
    "freight-class70":  (class70, "Southampton", "BLUE", "WHITE", P, L, -14, 2185),
    "freight-class68":  (class68, "Crewe", "ORANGE", "WHITE", P, (0.76, 90), -14, 2064),
    "freight-class88":  (class88, "Carlisle", "LEAF", "INK", P, (0.76, 90), -14, 2064),
    "freight-class92":  (class92, "Folkestone", "RED", "WHITE", P, L, -14, 2150),
    "freight-class99":  (class99, "Ipswich", "MIDNIGHT", "CREAM", P, (0.70, 90), -14, 2314),
    "leaf-train":       (leaf_train, "Leaf Train", "FOREST", "YELLOW", (1.10, 62), (0.74, 90), 0, 2036),
    "measurement-train": (measuring_train, "Flying Banana", "NAVY", "YELLOW", (1.42, 62), (0.84, 90), 0, 1790),
    "tamper":           (tamper, "Tamper", "GREEN", "WHITE", (0.80, 62), (0.575, 90), -14, 3048),
    "rail-crane":       (crane, "Crane", "RED", "WHITE", (0.66, 92), (0.94, 122), -50, 1740),
    "snow-plough":      (snow_plough, "Snow Plough", "BLUE", "WHITE", (1.30, 110), (0.80, 122), -50, 704),
    "ballast-cleaner":  (ballast_cleaner, "Ballast", "UMBER", "YELLOW", (0.70, 62), (0.52, 90), -14, 2880),
}
TOYS = {}
STRIPS = tuple(TRAINS)           # the small picture of the facts box
