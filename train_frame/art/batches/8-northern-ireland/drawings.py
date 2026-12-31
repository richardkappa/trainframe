"""Batch 8: trains in Northern Ireland."""
import trains as T
from shapes.tram import curve
from trainart import Pen

# ---- Class 3000 and Class 4000: the same car, different fronts -----------------------------------------------------
CAB3000 = "M2300,14 L170,14 C140,16 122,26 114,52 L78,214 Q70,250 70,276 V322 Q72,340 88,340 H190 L212,300 H2300Z"
CAB4000 = "M2300,14 L236,14 C190,16 160,32 142,66 L84,214 Q68,252 66,280 V322 Q68,340 86,340 H190 L212,300 H2300Z"
def _caf(new):
    cab = CAB4000 if new else CAB3000; p = Pen(); p.rail(); p.path("M250,280 H2300 V300 H250Z", "INK")
    for a, b, y, kind in ((640, 800, 354, "panels"), (820, 980, 350, "louvre"), (1000, 1160, 358, "vent"), (1180, 1380, 346, "panels"), (1400, 1560, 354, "fan"), (1580, 1700, 350, "louvre")):
        p.box(a, b, y, kind)
    p.bogie(270, 510); p.bogie(1870, 2110); p.coupler(); p.path(cab, "NAVY", 12); p.clip(cab)
    p.rect(20, 0, 2310, 52, "STEEL"); p.rect(20, 238, 2310, 310, "ROOF"); p.rect(300, 84, 2310, 206, "BAND")
    if new:                                                       # a sloped black screen, yellow only below it
        p.path("M20,0 H330 C262,30 214,110 188,350 H20Z", "ROOF"); p.path("M20,62 H196 C164,110 140,170 126,222 H20Z", "INK"); p.path("M20,222 H128 L116,290 H20Z", "YELLOW")
    else:                                                         # yellow round the complete screen
        p.path("M20,0 H232 L206,350 H20Z", "ROOF"); p.path("M20,30 H168 L122,290 H20Z", "YELLOW"); p.path("M20,72 H152 L126,206 H20Z", "INK")
    p.path("M20,290 H206 V350 H20Z", "ROOF"); p.unclip(); p.path(cab, w=9)
    if new: p.path("M150,78 H176 C152,118 132,166 118,214 H92Z", "GLASS"); p.path("M160,80 h12 l-52,132 h-14Z", "SHINE")
    else: p.path("M116,84 H142 L118,198 H92Z", "GLASS"); p.path("M124,84 h12 l-24,114 h-12Z", "SHINE")
    p.path("M84,240 H108 L104,270 H78Z", "INK", 3); p.circ(94, 254, 8, "WHITE")
    p.path("M254,92 H300 V188 H232Z" if new else "M234,92 H296 V188 H220Z", "GLASS", 5); p.rect(318, 66, 394, 292, "NAVY", 0, 5); p.glass(332, 92, 380, 192, 5, 5, split=142)
    for i, (a, b) in enumerate(((420, 580), (870, 1040), (1056, 1226), (1242, 1412), (1770, 1930), (1946, 2106), (2122, 2270))): p.glass(a, 94, b, 196, 6, slot=116 if i in (1, 4) else None)
    for x in (610, 1590):
        p.doors(x, 160, "NAVY", 66, 290, None, (90, 196), 42, 18); p.button(x+168, 150)
    p.rect(470, 256, 540, 262, "NAVY"); p.path("M700,14 L712,0 H1100 L1112,14Z", "STEEL", 5); p.path("M1300,14 L1312,0 H1700 L1712,14Z", "STEEL", 5)
    p.bellows(2300, 60, 50, 290)
    if T.FOLLOW:
        p.bogie(2520, 2760); p.path("M2360,14 H3000 V300 H2360Z", "NAVY", 9); p.rect(2365, 19, 3000, 52, "STEEL"); p.rect(2365, 238, 3000, 296, "ROOF"); p.rect(2380, 84, 3000, 206, "BAND")
        for a in (2396, 2566, 2736): p.glass(a, 94, a+154, 196, 6)
    return "".join(p.o)

def class3000(): return _caf(False)
def class4000(): return _caf(True)

# ---- Enterprise: 201 Class engine and coaches ----------------------------------------------------------------------
LOCO = "M196,16 H1890 L1950,52 L2002,184 V288 H70 V196 L138,54 Q156,16 196,16Z"
def enterprise():
    end = 2072; p = Pen(); p.rail(); p.path(f"M100,280 H{end-100} V310 H100Z", "INK"); p.box(780, 1290, 362); p.line(796, 332, 1274, 332, 4)
    for m in (440, 1632):                                         # each bogie has three axles
        for x in (m-185, m, m+185): p.circ(x, 334, 50, "INK"); p.circ(x, 334, 36, "STEEL"); p.circ(x, 334, 12, "INK")
        p.path(f"M{m-250},296 H{m+250} L{m+232},330 H{m-232}Z", "STEEL", 6)
        for x in (m-185, m, m+185): p.rect(x-20, 312, x+20, 346, "STEEL", 4, 5); p.circ(x, 330, 8, "SHINE", 3)
    p.rect(36, 268, 76, 300, "INK", 2, 6); p.rect(20, 254, 38, 312, "BAND", 3, 5); p.rect(end-76, 268, end-36, 300, "INK", 2, 6)
    p.path("M70,288 H170 L150,344 H84Z", "INK", 6)
    p.path(LOCO, "WHITE", 12); p.clip(LOCO); p.rect(40, 0, end, 44, "ROOF"); p.rect(40, 262, end, 292, "STEEL")
    p.path("M700,262 C760,130 900,60 1100,44 H1640 C1480,90 1420,180 1400,262Z", "ROSE"); p.path("M860,262 C900,170 1000,110 1150,96 H1420 C1320,140 1280,200 1270,262Z", "PLUM")
    curve(p, "M730,262 C790,140 930,78 1110,66 H1580", "WHITE", 8); curve(p, "M830,262 C880,160 990,96 1150,84 H1480", "WHITE", 8)
    p.path("M40,50 H168 L104,190 H40Z", "INK"); p.path("M40,188 H150 L132,262 H40Z", "YELLOW"); p.path(f"M{end-40},50 H{end-150} L{end-92},190 H{end-40}Z", "INK")
    p.unclip(); p.path(LOCO, w=9)
    p.path("M146,62 H164 L108,180 H92Z", "GLASS"); p.path("M150,66 h9 l-52,110 h-9Z", "SHINE"); p.circ(90, 226, 8, "WHITE", 4); p.circ(112, 226, 8, "RED", 4)
    p.path("M222,72 H318 V166 H180Z", "GLASS", 6); p.path("M262,76 h20 l-34,86 h-20Z", "SHINE"); p.line(264, 72, 264, 166, 6)
    for a in (370, 1760): p.rect(a, 60, a+78, 284, "WHITE", 4, 5); p.glass(a+16, 82, a+62, 160, 4, 5); p.line(a-12, 180, a-12, 270, 5, "STEEL"); p.line(a+90, 180, a+90, 270, 5, "STEEL")
    for a, b in ((930, 1100), (1116, 1286)):                      # grilles
        p.rect(a, 112, b, 226, "INK", 4, 5)
        for y in range(128, 220, 16): p.line(a+12, y, b-12, y, 4, "STEEL")
    p.path("M560,16 L572,2 H820 L832,16Z", "ROOF", 5)
    for x in (1360, 1500): p.circ(x, 10, 28, "STEEL", 5)
    p.rect(1300, 17, 1560, 44, "ROOF")
    if T.FOLLOW:                                                  # the first coach
        x = end+22; p.link(x-70, x+30, 284); p.bogie(x+190, x+446); p.path(f"M{x},288 V40 Q{x},14 {x+26},14 H{x+1600} V288Z", "ROOF", 9)
        p.rect(x+5, 86, x+1600, 204, "BAND"); p.rect(x+5, 236, x+1600, 256, "PLUM"); p.rect(x+40, 62, x+126, 284, "ROOF", 4, 5); p.glass(x+58, 90, x+108, 180, 5, 5)
        for i in range(6): p.glass(x+170+i*200, 96, x+350+i*200, 194, 10, 5)
    return "".join(p.o)

# ---- small toy trains, 108 x 44 ------------------------------------------------------------------------------------
def _toy(new):
    def draw(p):
        d = "M87,2 H42 Q34,2 31,9 L22,26 V33 H87Z" if new else "M87,2 H32 Q26,2 25,8 L22,26 V33 H87Z"
        p.clip(d); p.rect(20, 2, 107, 33, "BLUE"); p.rect(20, 27, 107, 33, "WHITE"); p.rect(20, 2, 107, 6, "BAND")
        if new: p.path("M20,0 H48 L36,34 H20Z", "WHITE"); p.path("M20,6 H39 L31,22 H20Z", "INK"); p.rect(20, 22, 31, 29, "YELLOW")
        else: p.path("M20,0 H36 L33,34 H20Z", "YELLOW"); p.path("M20,8 H31 L29,20 H20Z", "INK"); p.rect(20, 29, 34, 33, "WHITE")
        p.rect(38, 11, 42, 21, "WHITE", 1); p.rect(47, 7, 63, 32, "BLUE", 0, 2); p.rect(50, 11, 54, 21, "WHITE"); p.rect(56, 11, 60, 21, "WHITE"); p.line(55, 21, 55, 31, 1.6)
        p.rect(68, 11, 82, 21, "WHITE", 1); p.unclip(); p.path(d, w=2)
    return draw

def toy_enterprise(p):
    d = "M97,4 H36 L28,12 L20,24 V33 H97Z"
    p.clip(d); p.rect(18, 2, 107, 33, "WHITE"); p.rect(18, 29, 107, 33, "BAND"); p.path("M52,29 Q58,12 74,8 H92 Q82,16 80,29Z", "ROSE"); p.path("M60,29 Q64,18 76,15 H80 Q74,22 73,29Z", "PLUM")
    p.path("M18,6 H37 L27,22 H18Z", "INK"); p.rect(18, 22, 28, 29, "YELLOW"); p.path("M41,10 H48 V19 H36Z", "INK"); p.unclip(); p.path(d, w=2)

BIG = ((1.45, 62), (1.18, 88))
TRAINS = {
    "class3000-ni-railways": (class3000,  "Bangor",  "WHITE", "NAVY",  *BIG, 0, 2364),
    "class4000-ni-railways": (class4000,  "Larne",   "CREAM", "NAVY", *BIG, 0, 2364),
    "enterprise-201":        (enterprise, "Belfast", "GREEN", "WHITE", (1.40, 72), (1.06, 88), 0, 2084),
}
TOYS = {"class3000-ni-railways": (_toy(False), 22, 87), "class4000-ni-railways": (_toy(True), 22, 87), "enterprise-201": (toy_enterprise, 20, 97)}
