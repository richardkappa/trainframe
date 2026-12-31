"""Batch 12: more work trains. They are never in a timetable, so they have no class."""
import importlib.util, os
import trains as T
from trainart import C, Pen

# The parts that all work trains share are in batch 10: buffers, doors, grilles, stones and the Class 66.
_spec = importlib.util.spec_from_file_location("work_parts", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "10-freight-service", "drawings.py"))
W = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(W)
buffers, slats, bars, cab_door, lamp, pebble, wheels2 = W.buffers, W.slats, W.bars, W.cab_door, W.lamp, W.pebble, W.wheels2

def cable(p, d, core="ROOF", w=13):
    """A wire, pipe or handrail that is visible on dark and on light backgrounds."""
    p.path(d, w=w); p.o.append(p.o[-1].replace(f'stroke-width="{w}"', f'stroke-width="{w-8}"').replace(C["INK"], C[core]))

def railing(p, x0, x1, y=170, y1=262):
    n = max(1, round((x1-x0)/95))
    for i in range(n+1): x = x0+(x1-x0)*i/n; cable(p, f"M{x:.0f},{y} V{y1}", "WHITE")
    for q in (y, (y+y1)//2): cable(p, f"M{x0},{q} H{x1}", "WHITE")

# ---- stoneblower ----------------------------------------------------------------------------------
def blower(p, x):
    """Work unit: it lifts the rail, puts pipes down and blows small stones under the sleepers."""
    p.rect(x-92, 176, x+92, 226, "RED", 6, 7); p.circ(x, 201, 15, "STEEL", 5)
    for q in (-64, -22, 22, 64):
        p.rect(x+q-13, 226, x+q+13, 290, "ROOF", 2, 5); p.path(f"M{x+q-13},290 H{x+q+13} L{x+q+6},378 H{x+q-6}Z", "SHINE", 5)
    for a, y in ((-118, 366), (-100, 344), (-43, 352), (0, 368), (2, 336), (43, 350), (102, 346), (122, 368), (-140, 350), (142, 344)): p.circ(x+a, y, 8, "WHITE", 4)

def stoneblower():
    p = Pen(); p.rail()
    p.bogie(230, 410); p.bogie(1010, 1190); p.bogie(1760, 1940); p.bogie(2830, 3010); buffers(p, 0); buffers(p, 3220, True)
    # first vehicle: cab, hopper full of small stones, engine
    p.path("M44,240 H1250 V286 H44Z", "YELLOW", 9)
    for a in range(520, 960, 110): p.rect(a, 250, a+76, 276, "STEEL", 3, 4)
    blower(p, 1400)
    p.path("M1210,286 V120 H1600 V170 H1290 L1262,286Z", "YELLOW", 9)
    W.stones(p, 540, 1000, 80, 14)
    p.path("M510,60 H1030 V150 L960,240 H580 L510,150Z", "YELLOW", 11)                                               # hopper
    for a in (600, 690, 780, 870, 960): p.line(a, 76, a, 150, 5)
    p.path("M530,152 H1010", w=6); p.rect(700, 176, 840, 222, "STEEL", 4, 6)
    p.rect(1050, 40, 1470, 176, "YELLOW", 4, 10); slats(p, 1074, 64, 1230, 156, "STEEL", 15)
    p.rect(1256, 62, 1350, 160, "YELLOW", 3, 5); p.rect(1366, 62, 1450, 160, "YELLOW", 3, 5); p.rect(1110, 20, 1160, 40, "STEEL", 3, 6)
    p.rect(1050, 170, 1230, 240, "YELLOW", 0, 8)
    cab = "M52,250 V60 Q52,42 70,42 H470 V250Z"
    p.path(cab, "YELLOW", 12); p.path("M64,160 V62 H138 V160Z", "GLASS", 6); p.path("M78,148 L100,72 H114 L92,148Z", "SHINE")
    p.glass(160, 66, 262, 160, 5, 6); cab_door(p, 296, "YELLOW", 58, 244, 66); p.glass(392, 66, 452, 160, 5, 6); p.circ(72, 206, 13, "WHITE", 5)
    # crane that fills the hopper, folded on the roof
    p.path("M20,214 V8 Q20,-14 42,-16 H76 V20 H60 V214Z", "YELLOW", 8); p.path("M40,-22 H480 L560,-4 V18 H66Z", "YELLOW", 8); p.line(110, 0, 440, 0, 9); p.line(110, 0, 440, 0, 3, "SHINE")
    p.circ(52, 0, 13, "STEEL", 5); p.circ(536, 6, 11, "STEEL", 5); p.path("M10,90 Q-10,140 14,196", w=8)
    # second vehicle: one long body with a cab at the end
    p.rect(1600, 60, 1640, 236, "STEEL", 2, 6)
    p.path("M1640,240 H3176 V286 H1640Z", "YELLOW", 9); p.path("M2140,276 H2560 L2530,350 H2170Z", "YELLOW", 8); bars(p, 2200, 290, 2380, 338, "STEEL", 15); p.rect(2400, 290, 2510, 338, "STEEL", 3, 5)
    body = "M1640,250 V62 Q1640,42 1660,42 H3150 Q3168,42 3168,60 V250Z"
    p.path(body, "YELLOW", 12); p.clip(body); p.rect(1630, 30, 2720, 66, "ROOF"); p.unclip(); p.line(1646, 66, 2720, 66, 5); p.path(body, w=9)
    slats(p, 1680, 90, 1850, 210, "STEEL", 15)
    for a in (1880, 2080, 2280): p.rect(a, 86, a+184, 226, "YELLOW", 3, 5); p.line(a+162, 146, a+162, 170, 5)
    p.rect(2492, 78, 2700, 172, "YELLOW", 3, 5); p.path("M2492,232 L2560,190 H2700", w=5)
    cab_door(p, 2740, "YELLOW", 60, 244, 66); p.glass(2850, 66, 2950, 160, 5, 6); p.glass(2974, 66, 3060, 160, 5, 6)
    p.path("M3156,160 V62 H3082 V160Z", "GLASS", 6); p.path("M3096,148 L3118,72 H3132 L3110,148Z", "SHINE"); p.circ(3148, 206, 13, "WHITE", 5)
    p.rect(2830, 26, 3110, 42, "STEEL", 3, 6)
    for a in (3060, 3104): p.circ(a, 18, 14, "WHITE", 5)
    p.path("M2790,26 V8 H2820 V26", "ORANGE", 5)
    return "".join(p.o)

# ---- rail grinding train ---------------------------------------------------------------------------
def spark(p, x, y, r=13, f="YELLOW"): p.path(f"M{x-r},{y} L{x-3},{y-4} L{x},{y-r} L{x+3},{y-4} L{x+r},{y} L{x+3},{y+4} L{x},{y+r} L{x-3},{y+4}Z", f, 3)

def buggy(p, x):
    """Four motors with round grinding stones on the rail, and the sparks."""
    p.path(f"M{x-196},278 H{x+196} V304 H{x-196}Z", "RED", 7)
    for i in range(4):
        a = x-144+i*96
        p.path(f"M{a+8},380 L{a+66},318 L{a+58},348 L{a+92},338 L{a+70},362 L{a+100},366 L{a+66},380Z", "YELLOW", 4); p.path(f"M{a+16},380 L{a+46},350 L{a+48},364 L{a+66},368 L{a+50},380Z", "ORANGE")
        p.rect(a-28, 262, a+28, 334, "ROOF", 6, 6); p.line(a-12, 276, a-12, 322, 4); p.line(a+10, 276, a+10, 322, 4)
        p.rect(a-12, 334, a+12, 350, "STEEL", 0, 5); p.rect(a-36, 350, a+36, 380, "SHINE", 4, 7)

def car(p, x, n, roof="ROOF"):
    """Yellow body with a grey roof; the pipe for the water is along the side."""
    b = f"M{x},238 V56 L{x+26},20 H{x+n-26} L{x+n},56 V238Z"
    p.path(b, "YELLOW", 11); p.clip(b); p.rect(x-5, 10, x+n+5, 56, roof); p.unclip(); p.line(x+4, 56, x+n-4, 56, 5); p.path(b, w=9)
    p.path(f"M{x},238 H{x+n} V268 H{x}Z", "BAND", 7); cable(p, f"M{x+10},253 H{x+n-10}", "WHITE", 15)

def rail_grinder():
    p = Pen(); p.rail()
    wheels2(p, 300, 105, 46); wheels2(p, 860, 105, 46); p.box(500, 660, 350, "vent", 268); buffers(p, 0, y=298)
    # the control car. It is shorter than the real one.
    front = "M44,268 V196 L56,184 L92,70 L70,56 L104,18 H1050 L1078,56 V268Z"
    p.path(front, "YELLOW", 12); p.clip(front); p.rect(130, 10, 1090, 56, "ROOF"); p.path("M40,60 L104,10 H150 L118,64Z", "BAND"); p.unclip()
    p.path("M62,182 L98,70 H186 V182Z", "GLASS", 7); p.line(134, 72, 122, 180, 7); p.path("M80,170 L106,84 H118 L94,170Z", "SHINE"); p.line(130, 56, 1070, 56, 5); p.path(front, w=9)
    p.rect(40, 238, 1078, 268, "BAND", 0, 7); cable(p, "M70,253 H1066", "WHITE", 15)
    p.circ(76, 218, 12, "WHITE", 5); p.circ(110, 218, 12, "WHITE", 5)
    p.path("M36,182 V150 H20 V126 L-2,120 V104 L30,106 H52 V182Z", "RED", 6)                                              # water cannon
    cable(p, "M44,252 V182", "WHITE", 15)
    p.glass(226, 76, 326, 150, 5, 6); p.line(276, 80, 276, 148, 5); slats(p, 350, 80, 420, 222, "STEEL", 14)
    cab_door(p, 460, "YELLOW", 66, 234, 66); p.glass(576, 82, 632, 142, 4, 6); bars(p, 860, 80, 1040, 200, "STEEL", 15)
    for a in (670, 760): p.rect(a, 74, a+80, 224, "YELLOW", 3, 5)
    # the car that does the work
    p.rect(1078, 70, 1130, 250, "STEEL", 2, 6)
    wheels2(p, 1280, 85, 46); wheels2(p, 2560, 85, 46); buggy(p, 1650); buggy(p, 2130)
    car(p, 1130, 1580)
    for a in (1170, 1470, 1770, 2070, 2370): p.rect(a, 78, a+280, 222, "YELLOW", 3, 5); p.rect(a+20, 96, a+76, 124, "STEEL", 2, 4)
    slats(p, 1600, 92, 1730, 206, "STEEL", 15); slats(p, 2200, 92, 2330, 206, "STEEL", 15)
    for x, y, r in ((1476, 342, 12), (1890, 352, 14), (1916, 318, 11), (2370, 350, 14), (2398, 316, 11), (1450, 366, 9), (1932, 364, 9), (2412, 362, 9)): spark(p, x, y, r)
    if T.FOLLOW: p.rect(2710, 70, 2762, 250, "STEEL", 2, 6); wheels2(p, 2910, 85, 46); buggy(p, 3300); car(p, 2762, 1580)
    return "".join(p.o)

# ---- long welded rail train ------------------------------------------------------------------------
RAILS = ((96, "ORANGE"), (120, "UMBER"), (144, "ORANGE"), (178, "UMBER"), (202, "ORANGE"), (226, "UMBER"))
def steel_rail(p, d, f="ORANGE"): p.path(d, w=22); p.o.append(p.o[-1].replace('stroke-width="22"', 'stroke-width="12"').replace(C["INK"], C[f]))

def rail_wagon(p, x, n=1130):
    buffers(p, x-44); buffers(p, x+n+44, True); p.bogie(x+130, x+300); p.bogie(x+n-300, x+n-130)
    p.path(f"M{x},250 H{x+n} V286 H{x+n-370} L{x+n-420},312 H{x+420} L{x+370},286 H{x}Z", "BAND", 7); p.rect(x-6, 240, x+n+6, 256, "SHINE", 2, 5)

def posts(p, x, y0=76):
    """Frame that holds the long rails: posts, and rollers below each layer."""
    p.rect(x-17, y0, x+17, 252, "YELLOW", 3, 7)
    for y in (161, 236): p.rect(x-30, y-5, x+30, y+7, "ROOF", 5, 5)

def rail_train():
    """The last wagon comes first: the rails slide off it to the ground, and the train goes away to the right."""
    p = Pen(); p.rail(-30)
    A, B, end = 500, 1730, 2850
    rail_wagon(p, A); rail_wagon(p, B)
    for y, f in RAILS: steel_rail(p, f"M{A+110},{y} H{end}", f)
    # one rail goes down through the chute
    steel_rail(p, f"M-10,368 C190,366 300,330 {A-30},206 C{A+30},164 {A+110},144 {A+230},144")
    p.path(f"M{A-54},250 L{A-34},158 H{A+2} L{A+30},250Z", "YELLOW", 8); p.circ(A-16, 236, 15, "ROOF", 6); p.circ(A-20, 170, 13, "ROOF", 5)
    for w in (A, B):
        for a in (240, 560, 880): posts(p, w+a)
        railing(p, w+20 if w == B else w+60, w+150, 176, 240)
    for w in (B+1090,): posts(p, w)
    p.path(f"M{A+690},66 H{A+790} V246 H{A+690}Z", "RED", 8); p.circ(A+740, 110, 16, "ROOF", 6); p.circ(A+740, 200, 16, "ROOF", 6)          # clamp
    if T.FOLLOW: W.loco66(p, 2912)
    return "".join(p.o)

# ---- the two trains that use the Windhoff vehicle -----------------------------------------------------
def windhoff_cab(p, side="YELLOW", roof="ROOF", x=0, back=False, long=330, front="YELLOW", top=34):
    """Cab with a sloped windscreen at the end of a flat vehicle. x is the end with the buffers."""
    s = -1 if back else 1; X = lambda v: x+s*v
    r = lambda a, y0, b, y1, f, *z: p.rect(min(X(a), X(b)), y0, max(X(a), X(b)), y1, f, *z)
    c = f"M{X(48)},268 V196 L{X(92)},{top+34} L{X(134)},{top} H{X(long)} V268Z"
    p.path(c, side, 12); p.clip(c)
    if front != side: p.path(f"M{X(30)},280 V{top-9} H{X(200)} L{X(152)},{top+44} V280Z", front)
    p.path(f"M{X(60)},{top+36} L{X(134)},{top-9} H{X(long+9)} V{top+30} H{X(140)} L{X(120)},{top+44}Z", roof); p.unclip()
    p.path(f"M{X(60)},182 L{X(98)},{top+44} H{X(142)} V182Z", "GLASS", 6); p.path(f"M{X(82)},170 L{X(108)},{top+56} H{X(120)} L{X(97)},170Z", "SHINE")
    p.path(c, w=9); p.circ(X(74), 220, 12, "WHITE", 5); p.circ(X(108), 220, 12, "WHITE", 5)
    a = min(X(176), X(258)); p.glass(a, top+48, a+82, 160, 5, 6)
    r(60, 268, 150, 330, "BAND", 4, 6)

def deck(p, x0, x1):
    p.path(f"M{x0},262 H{x1} V290 H{x1-460} L{x1-500},326 H{x0+560} L{x0+520},290 H{x0}Z", "BAND", 7); p.rect(x0-4, 254, x1+4, 268, "SHINE", 2, 5)

def weed(p, x, h=40):
    for a, b in ((-22, .7), (0, 1), (22, .75)): p.path(f"M{x-5},384 Q{x+a*.3-8:.0f},{384-h*b*.6:.0f} {x+a},{384-h*b:.0f} Q{x+a*.4+9:.0f},{384-h*b*.5:.0f} {x+7},384Z", "LEAF", 3.5)

def spray(p, x):
    p.rect(x-20, 316, x+20, 332, "YELLOW", 3, 5); p.path(f"M{x-10},332 L{x-54},380 H{x+54} L{x+10},332Z", "WHITE", 4)
    for q in (-30, -10, 10, 30): p.line(x+q*.2, 340, x+q, 374, 4, "SKY")

def big_tank(p, x0, x1):
    p.rect(x0, 52, x1, 236, "ROOF", 16, 10); p.rect(x0+26, 78, x1-26, 92, "WHITE", 7); p.rect(x0+18, 196, x1-18, 224, "SHINE", 8)
    for a in (x0+16, x1-16): p.line(a, 62, a, 226, 6)
    p.rect((x0+x1)/2-40, 34, (x0+x1)/2+40, 52, "STEEL", 4, 6)
    for a in (x0+80, x1-80): p.path(f"M{a-34},256 L{a-20},226 H{a+20} L{a+34},256Z", "STEEL", 6)

def mpv():
    """A pair of vehicles with the tanks for the weed work."""
    p = Pen(); p.rail(); buffers(p, 0); p.bogie(220, 400); p.bogie(1610, 1790)
    deck(p, 330, 1990); windhoff_cab(p, "BLUE", x=0, long=390)
    railing(p, 430, 560); big_tank(p, 590, 1290)
    p.rect(1330, 74, 1620, 256, "STEEL", 6, 9); slats(p, 1352, 98, 1470, 190, "ROOF", 15); p.circ(1548, 142, 36, "ROOF", 6); p.line(1548, 142, 1568, 122, 5); p.rect(1500, 200, 1600, 238, "ROOF", 3, 5)
    p.path("M1290,214 H1330", w=11); railing(p, 1650, 1960)
    spray(p, 800); spray(p, 1130)
    for x, h in ((500, 44), (590, 34), (680, 50), (960, 40), (1290, 46), (1400, 36), (1500, 48)): weed(p, x, h)
    if T.FOLLOW:
        x = 2030; p.link(x-60, x+20, 276); p.bogie(x+210, x+390); p.bogie(x+1610, x+1790); deck(p, x, x+1680); p.rect(x+60, 60, x+560, 256, "ROOF", 6, 9)
        for a in range(x+110, x+540, 50): p.line(a, 76, a, 240, 4)
        big_tank(p, x+610, x+1310); railing(p, x+1350, x+1570); windhoff_cab(p, "BLUE", x=x+2010, back=True, long=390); buffers(p, x+2010, True)
    return "".join(p.o)

def drum(p, x, y=178, r=66):
    """A drum with new wire."""
    p.path(f"M{x-52},256 L{x-8},{y} H{x+8} L{x+52},256Z", "YELLOW", 7)
    p.circ(x, y, r, "ROOF", 8); p.circ(x, y, r-15, "ORANGE", 5); p.circ(x, y, r-29, "UMBER", 4); p.circ(x, y, 12, "STEEL", 5)

def worker(p, x, y):
    """A person with a helmet and an orange jacket. y is at the feet."""
    p.rect(x-15, y-46, x+15, y, "NAVY", 3, 5); p.rect(x-21, y-94, x+21, y-42, "ORANGE", 8, 6); p.line(x-19, y-66, x+19, y-66, 6, "WHITE")
    p.circ(x, y-110, 15, "IVORY", 5); p.path(f"M{x-21},{y-114} Q{x-18},{y-137} {x},{y-137} Q{x+18},{y-137} {x+21},{y-114}Z", "WHITE", 5)

def wire_train():
    p = Pen(); p.rail(); buffers(p, 0); p.bogie(220, 400); p.bogie(1610, 1790)
    # the wire: from the drum, over the arm, up to its place above the train
    cable(p, "M686,118 C780,40 900,-20 1056,-20 H5200", "ORANGE", 15)
    deck(p, 330, 1990); windhoff_cab(p, "YELLOW", "WHITE", long=520, top=62)
    p.rect(300, 92, 366, 262, "YELLOW", 3, 5); p.glass(312, 108, 354, 164, 4, 5); p.line(388, 150, 388, 256, 4, "WHITE"); p.glass(414, 110, 474, 160, 5, 6)
    p.rect(300, 46, 350, 62, "STEEL", 3, 5); p.path("M210,62 V44 H240 V62", "ORANGE", 5)
    drum(p, 650); drum(p, 810)
    p.path("M900,256 V206 H1010 V256Z", "YELLOW", 8); p.path("M932,212 L1020,20 L1046,30 L972,212Z", "YELLOW", 7); p.circ(952, 208, 15, "STEEL", 5); p.circ(1040, 10, 20, "STEEL", 6)   # arm with a roller
    # platform that lifts the workers
    cable(p, "M1180,250 L1420,178 M1180,178 L1420,250", "YELLOW", 20)
    p.rect(1110, 160, 1530, 182, "YELLOW", 3, 7); worker(p, 1220, 160); worker(p, 1420, 160)
    cable(p, "M1238,82 L1262,-12", "ORANGE", 18); cable(p, "M1402,82 L1378,-12", "ORANGE", 18)
    for x in (1110, 1215, 1320, 1425, 1530): cable(p, f"M{x},108 V160", "WHITE")
    cable(p, "M1110,108 H1530", "WHITE")
    # steel masts for the wires
    railing(p, 1590, 1960, 176, 254)
    for y in (240, 214): p.rect(1570, y-12, 1980, y+8, "ROOF", 2, 6)
    if T.FOLLOW:
        x = 2050; buffers(p, x-44); p.bogie(x+210, x+390); p.bogie(x+1500, x+1680); deck(p, x, x+1900)
        for a in (170, 330, 490): drum(p, x+a)
        p.rect(x+640, 90, x+940, 256, "YELLOW", 6, 10); p.glass(x+664, 112, x+760, 180, 5, 6); slats(p, x+790, 116, x+914, 220, "STEEL", 15)
        for y in (240, 214, 188): p.rect(x+1000, y-12, x+1860, y+8, "ROOF", 2, 6)
    return "".join(p.o)

# folder: (function, title, background, title ink, portrait (scale, x), landscape (scale, x), cut-out x0, x1)
TRAINS = {
    "stoneblower":  (stoneblower, "Stoneblower", "TEAL", "YELLOW", (0.70, 62), (0.54, 90), -14, 3234),
    "rail-grinder": (rail_grinder, "Rail Grinder", "PLUM", "YELLOW", (0.62, 62), (0.62, 90), -14, 2724),
    "rail-train":   (rail_train, "Rail Train", "BLUE", "WHITE", (0.80, 72), (0.50, 90), -24, 2900),
    "wire-train":   (wire_train, "Wire Train", "GREEN", "WHITE", (0.74, 62), (0.74, 90), -14, 2036),
    "windhoff-mpv": (mpv, "Track Helper", "RED", "WHITE", (0.90, 62), (0.74, 90), -14, 2036),
}
TOYS = {}
STRIPS = tuple(TRAINS)           # the small picture of the facts box
