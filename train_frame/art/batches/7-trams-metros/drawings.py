"""Batch 7: trams and city metros outside London. The low-floor trams use art/shapes/tram.py."""
import trains as T
from shapes import tram
from shapes.tram import curve, leaf, pantograph, pod, wheels
from trainart import Pen

# ---- Urbos 3: West Midlands and Edinburgh --------------------------------------------------------------------------
def _urbos(body, arch, cab_low, top=None, door="BAND", line=None):
    def nose(p):
        p.path("M30,20 H330 C262,90 236,190 214,262 C206,292 180,300 150,300 H30Z", "INK")
        p.path("M30,262 H140 C186,262 196,246 214,250 L236,346 H30Z", cab_low)
        curve(p, "M338,34 C262,96 236,176 212,246 C202,276 180,286 146,288 H50", arch, 24)
        if line: curve(p, "M56,262 C110,270 160,268 190,250", line, 7)
    def over(p):
        p.path("M196,82 C218,62 246,54 270,52 C236,96 216,150 200,222 H112Z", "GLASS"); p.path("M206,80 L232,62 L150,222 H128Z", "SHINE")
        p.path("M84,268 L122,262 L128,272 L108,284 H76Z", "WHITE", 4)
    return tram.low_floor(tram.LONG_NOSE, body, nose, (("s", 330, 408), ("w", 426, 600), ("w", 616, 784)), top=top, door=door, over=over)

def west_midlands(): return _urbos("SKY", "ROOF", "SKY", door="WHITE")
def edinburgh(): return _urbos("WHITE", "WHITE", "WHITE", top="RED", door="INK", line="YELLOW")

# ---- Nottingham ----------------------------------------------------------------------------------------------------
def _housing(p, a, b):                                            # the large grey panel round the wheels of the Incentro
    p.path(f"M{a-20},346 L{a-6},288 Q{a},276 {a+14},276 H{b-14} Q{b},276 {b+6},288 L{b+20},346Z", "ROOF", 6)
    m = (a+b)/2
    for x in (m-85, m+85): p.path(f"M{x-62},350 Q{x-58},300 {x},300 Q{x+58},300 {x+62},350Z", "INK"); p.circ(x, 351, 33, "INK"); p.circ(x, 351, 20, "STEEL"); p.circ(x, 351, 8, "SHINE")

def incentro():
    def nose(p):
        p.path("M30,20 H330 V72 H30Z", "TEAL"); p.path("M30,72 H330 L300,234 H30Z", "INK"); p.path("M30,232 H262 L286,350 H30Z", "TEAL")
        p.path("M30,286 H250 V304 H30Z", "ROOF")
    def over(p):
        p.path("M150,92 Q158,76 172,76 H206 L156,220 H98Z", "GLASS"); p.path("M176,80 h18 l-52,138 h-18Z", "SHINE")
        p.glass(222, 92, 296, 214, 8, 6); p.circ(84, 258, 9, "WHITE", 4); p.circ(110, 258, 9, "YELLOW", 4)
    return tram.low_floor(tram.STEEP_NOSE, "ROOF", nose, (("s", 316, 392), ("w", 408, 590), ("w", 606, 784)), top="TEAL", door="WHITE", roof="TEAL",
                          housing=_housing, over=over, wheel_x=(505, 675), mid=(("d", 872, 1050), ("w", 1070, 1196), ("d", 1216, 1394)))

def citadis():
    def nose(p):
        p.path("M30,20 H420 C330,70 316,180 330,350 H30Z", "TEAL")
        p.path("M30,20 H270 C196,72 150,150 116,226 H30Z", "INK"); p.path("M30,316 H340 V350 H30Z", "ROOF")
        p.path("M236,84 H330 C312,130 306,180 306,226 H168 C186,170 208,120 236,84Z", "INK")
    def over(p):
        p.path("M166,116 C188,86 214,66 246,56 C202,102 166,166 142,222 H100Z", "GLASS"); p.path("M190,92 L214,74 L132,222 H114Z", "SHINE")
        p.path("M246,96 H310 C298,136 292,180 292,214 H190 C204,170 224,126 246,96Z", "GLASS"); p.path("M84,262 L128,246 L138,256 L110,278 H78Z", "WHITE", 4)
    nose_line = "H350 C262,42 206,74 164,130 L82,250 Q54,288 54,312 V326 Q56,346 82,346"
    return tram.low_floor(nose_line, "ROOF", nose, (("s", 346, 420), ("w", 436, 600), ("w", 616, 784)), top="TEAL", door="WHITE", roof="WHITE", over=over,
                          mid=(("d", 872, 1050), ("w", 1070, 1196), ("d", 1216, 1394)))

# ---- Blackpool -----------------------------------------------------------------------------------------------------
def flexity2():
    def lines(p, x0, x1):                                         # the purple lines cross each other
        for a in range(int(x0)-300, int(x1)+100, 190):
            curve(p, f"M{a},346 C{a+90},300 {a+190},330 {a+300},262", "PLUM", 6); curve(p, f"M{a},276 C{a+90},330 {a+190},290 {a+300},350", "PLUM", 6)
    def nose(p):
        p.path("M30,20 H330 L372,350 H30Z", "PLUM"); p.path("M30,66 H330 L340,240 H30Z", "INK"); p.path("M30,238 H346 L372,350 H30Z", "PLUM")
        for d in ("M40,300 C130,262 230,330 350,262", "M40,330 C130,340 230,270 350,338"): curve(p, d, "ROSE", 5)
    def over(p):
        p.path("M150,92 Q158,76 172,76 H210 L160,226 H92Z", "GLASS"); p.path("M178,80 h18 l-52,144 h-18Z", "SHINE")
        p.glass(226, 90, 306, 222, 8, 6); p.path("M78,256 L112,248 L120,258 L102,272 H72Z", "WHITE", 4)
    return tram.low_floor(tram.STEEP_NOSE, "WHITE", nose, (("s", 336, 414), ("w", 430, 600), ("w", 616, 784)), top="WHITE", door="WHITE", side=lines, over=over)

# ---- Manchester: two long sections, high floor ---------------------------------------------------------------------
M5000 = "M1392,38 H190 C150,38 128,50 118,78 L64,232 Q54,262 54,284 V318 Q56,336 78,336 H1392Z"
def m5000():
    p = Pen(); p.rail(); p.path("M420,300 H1460 V322 H420Z", "INK"); wheels(p, 250, 430, 1326, 1506)
    pod(p, 420, 800, "STEEL", 38); pantograph(p, 1060, 38); p.path(M5000, "ROOF", 12); p.clip(M5000)
    p.rect(300, 76, 1400, 218, "INK"); p.rect(300, 20, 1400, 52, "WHITE"); p.path("M30,20 H330 V350 H30Z", "YELLOW")
    p.path("M30,74 H172 C160,130 140,190 122,240 H30Z", "INK"); p.path("M54,240 L122,240 L104,286 H54Z", "INK")
    for i in range(6):
        for j in range(4 if i < 3 else 2): p.rect(346+i*28, 236+j*22, 358+i*28, 248+j*22, "YELLOW", 2)     # the yellow dots
    p.unclip(); p.path(M5000, w=9); p.path("M128,86 H158 C146,132 132,178 114,226 H78Z", "GLASS"); p.path("M136,86 h14 l-44,140 h-16Z", "SHINE")
    p.circ(88, 262, 9, "WHITE", 4); p.line(330, 42, 330, 334, 5); p.rect(196, 62, 276, 330, "YELLOW", 4, 5); p.glass(210, 86, 262, 212, 6, 5); p.line(288, 180, 288, 290, 5)
    for a, b in ((350, 496), (512, 640), (840, 986), (1002, 1126)): p.glass(a, 88, b, 208, 6)
    for x in (662, 1150):
        for q in (0, 80): leaf(p, x+q, x+q+80, "BAND", 66, 330, (84, 300))
    p.glass(1330, 88, 1380, 208, 6); p.bellows(1392, 50, 60, 324)
    if T.FOLLOW:
        p.path("M1442,38 H3000 V336 H1442Z", "ROOF", 9); p.rect(1447, 76, 3000, 218, "INK"); p.rect(1447, 43, 3000, 52, "WHITE")
        for q in (1514, 1594): leaf(p, q, q+80, "BAND", 66, 330, (84, 300))
        for a in (1456, 1694, 1860, 2020, 2180): p.glass(a, 88, a+(46 if a < 1500 else 146), 208, 6)
    return "".join(p.o)

# ---- Sheffield -----------------------------------------------------------------------------------------------------
DUEWAG = "M1176,40 H150 C122,40 112,50 106,76 L62,250 Q56,274 56,292 V326 Q58,346 82,346 H1176Z"
def supertram():
    p = Pen(); p.rail(); wheels(p, 300, 480); pod(p, 380, 760, "STEEL", 40); p.path("M130,38 V20 H250 V38Z", "RED", 6)
    p.path(DUEWAG, "BLUE", 12); p.clip(DUEWAG)
    p.path("M30,20 H1190 V66 H560 C460,66 420,76 372,96 L330,20Z", "WHITE"); p.path("M30,20 H352 C300,140 300,240 190,318 H30Z", "ORANGE")
    p.path("M30,20 H300 C262,140 250,230 160,300 H30Z", "RED"); p.path("M30,300 H240 V350 H30Z", "BLUE"); p.path("M30,82 H178 L142,214 H30Z", "INK")
    p.unclip(); p.path(DUEWAG, w=9); p.path("M112,92 H160 L132,206 H84Z", "GLASS"); p.path("M130,92 h18 l-30,114 h-18Z", "SHINE")
    p.rect(70, 254, 104, 276, "WHITE", 4, 4); p.path("M196,92 H268 C256,140 246,176 232,212 H166Z", "GLASS", 6)
    for a, b in ((330, 440), (456, 560), (768, 876), (1080, 1160)): p.glass(a, 92, b, 216, 8, 6)
    for x in (584, 900):
        for q in (0, 78): leaf(p, x+q, x+q+78, "ORANGE", 66, 336, (90, 296))
    p.bellows(1176, 46, 60, 326)
    if T.FOLLOW:
        for x0, w in ((1222, 1060), (2328, 1200)):
            wheels(p, x0+180, x0+360, x0+700, x0+880); 
            if x0 == 1222: pantograph(p, x0+300, 40)
            p.path(f"M{x0},40 H{x0+w} V346 H{x0}Z", "BLUE", 9); p.rect(x0+5, 45, x0+w-5, 66, "WHITE")
            for i in range(6): p.glass(x0+24+i*172, 92, x0+176+i*172, 216, 8, 6)
        p.bellows(2282, 46, 60, 326)
    return "".join(p.o)

CAB399 = "M1360,24 L318,24 C250,26 208,52 178,98 L98,232 Q70,268 66,292 V328 Q68,346 86,346 H1360Z"
def class399():
    p = Pen(); p.rail(); wheels(p, 262, 452, 1290, 1470); pod(p, 560, 1000, "STEEL", 24, 20); p.path(CAB399, "BLUE", 12); p.clip(CAB399)
    p.rect(300, 0, 1370, 48, "NAVY"); p.path("M20,0 H470 C440,120 450,250 380,350 H20Z", "YELLOW"); p.path("M20,0 H424 C390,120 400,250 330,350 H20Z", "RED")
    p.path("M20,0 H340 C274,28 240,60 218,102 L148,226 L20,240Z", "INK"); p.path("M20,300 H352 L330,350 H20Z", "BLUE"); p.path("M20,220 H156 L118,300 H20Z", "INK")
    p.unclip(); p.path(CAB399, w=9); p.path("M198,108 C222,72 250,50 284,40 L232,98 L152,218 H122Z", "GLASS"); p.path("M222,88 L248,64 L146,218 H132Z", "SHINE")
    p.path("M92,262 L138,254 L144,266 L122,282 H80Z", "WHITE", 4); p.path("M280,102 Q286,94 296,94 H372 V212 H234 Q224,212 230,200Z", "GLASS", 6)
    p.path("M316,98 h18 l-34,110 h-18Z", "SHINE")
    for a, b in ((482, 604), (800, 960), (976, 1090), (1290, 1350)): p.glass(a, 86, b, 214, 10, 6)
    for x in (624, 1114):
        for q in (0, 78): leaf(p, x+q, x+q+78, "ORANGE", 60, 336, (84, 296))
    p.bellows(1360, 46, 44, 326)
    if T.FOLLOW:
        p.path("M1406,24 H2320 V346 H1406Z", "BLUE", 9); p.rect(1411, 29, 2316, 48, "NAVY"); pantograph(p, 1700, 24)
        for i in range(5): p.glass(1428+i*176, 86, 1584+i*176, 214, 10, 6)
    return "".join(p.o)

# ---- Tyne and Wear -------------------------------------------------------------------------------------------------
CAB555 = "M1330,36 H196 C160,36 142,46 130,72 L80,206 Q64,246 64,272 V302 Q66,316 82,316 H218 L232,300 H1330Z"
def class555():
    p = Pen(); p.rail(); p.path("M230,290 H1420 V310 H230Z", "INK"); p.box(560, 760, 348, "panels", 296); p.box(790, 960, 344, "louvre", 296)
    p.bogie(330, 530, 36); p.bogie(1254, 1454, 36); p.coupler(); pod(p, 300, 560, "STEEL", 36); pod(p, 820, 1180, "STEEL", 36)
    p.path(CAB555, "YELLOW", 12); p.clip(CAB555)
    p.rect(420, 78, 1340, 202, "INK"); p.path("M470,202 H1340 V276 H410Z", "ROOF"); p.rect(20, 276, 1340, 320, "BAND"); p.path("M20,276 H400 V320 H20Z", "YELLOW")
    p.path("M30,56 H170 C150,110 128,170 112,216 H30Z", "INK"); p.path("M30,216 H112 L104,262 H30Z", "BAND")
    p.unclip(); p.path(CAB555, w=9); p.path("M144,74 H158 C142,118 124,164 106,208 H90Z", "GLASS"); p.path("M148,76 h8 l-46,130 h-10Z", "SHINE")
    p.path("M84,226 H106 L100,256 H76Z", "WHITE", 4); p.path("M200,88 H252 V196 H172Z", "GLASS", 6); p.rect(284, 62, 366, 292, "ROOF", 6, 5); p.glass(300, 84, 350, 200, 8, 5)
    for a, b in ((436, 580), (596, 676), (890, 976), (992, 1068), (1282, 1320)): p.glass(a, 90, b, 190, 8)
    for x in (698, 1090):
        p.rect(x, 62, x+170, 294, "YELLOW", 0, 6)
        for a in (x+16, x+94): p.glass(a, 84, a+60, 206, 14, 6)
        p.line(x+85, 64, x+85, 292, 7); p.button(x+176, 210)
    p.bellows(1330, 48, 56, 290)
    if T.FOLLOW:
        p.path("M1378,36 H2560 V300 H1378Z", "YELLOW", 9); p.rect(1383, 78, 2556, 202, "INK"); p.rect(1383, 202, 2556, 276, "ROOF"); p.rect(1383, 276, 2556, 296, "BAND")
        for a in (1400, 1552, 1704, 2050, 2200): p.glass(a, 90, a+136, 190, 8)
        p.rect(1862, 62, 2032, 294, "YELLOW", 0, 6)
        for a in (1878, 1956): p.glass(a, 84, a+60, 206, 14, 6)
        p.line(1947, 64, 1947, 292, 7)
    return "".join(p.o)

# ---- Glasgow -------------------------------------------------------------------------------------------------------
TUBE = "M1060,122 H170 C132,122 108,136 98,170 L74,262 Q66,296 72,322 Q76,336 96,336 H1060Z"
def glasgow():
    p = Pen(); p.rail(); p.path("M190,320 H1130 V344 H190Z", "INK"); wheels(p, 250, 415, 1010, 1175, r=27); p.coupler()
    p.path(TUBE, "WHITE", 12); p.clip(TUBE); p.rect(20, 110, 1070, 146, "ROOF"); p.rect(20, 314, 1070, 340, "STEEL")
    p.path("M20,100 H176 C146,150 132,240 142,340 H20Z", "INK"); curve(p, "M158,142 C132,190 122,250 128,318", "WHITE", 9)
    p.unclip(); p.path(TUBE, w=9); p.path("M112,160 H130 C116,200 108,250 106,290 H86Q92,210 112,160Z", "GLASS"); p.path("M116,166 h9 l-18,118 h-10Z", "SHINE")
    p.path("M206,172 H272 Q282,172 282,182 V256 H200 Q190,256 192,246Z", "GLASS", 7)
    for x in (340, 800):
        p.path(f"M{x-16},146 H{x+166} V318 H{x-16}Z", "ORANGE", 6)
        for a in (x, x+76): p.rect(a, 152, a+74, 316, "ORANGE", 0, 5); p.glass(a+13, 168, a+61, 262, 8, 5)
    for a, b in ((530, 646), (660, 776)): p.glass(a, 168, b, 262, 14, 6)
    p.glass(984, 168, 1046, 262, 14, 6); p.bellows(1060, 40, 140, 322)
    if T.FOLLOW:
        for x0 in (1100, 2010):
            wheels(p, x0+640, x0+805, r=27); p.path(f"M{x0},122 H{x0+870} V336 H{x0}Z", "WHITE", 9); p.rect(x0+5, 127, x0+865, 146, "ROOF"); p.rect(x0+5, 314, x0+865, 332, "STEEL")
            for a in (x0+30, x0+190, x0+530, x0+690): p.glass(a, 168, a+144, 262, 14, 6)
            for a in (x0+356, x0+432): p.rect(a, 146, a+74, 318, "ORANGE", 0, 5); p.glass(a+13, 168, a+61, 262, 8, 5)
        p.bellows(1970, 40, 140, 322)
    return "".join(p.o)

# ---- small toy trains, 108 x 44 ------------------------------------------------------------------------------------
def _toy(*a, **k): return lambda p: tram.toy(p, *a, **k)
def toy_555(p): 
    tram.toy(p, "YELLOW", "YELLOW", "YELLOW", low="ROOF", slope=5)
def toy_glasgow(p):                                               # small and round, no wire
    d = "M87,13 H34 Q26,13 24,20 L22,30 Q22,33 25,33 H87Z"
    p.clip(d); p.rect(20, 10, 107, 34, "WHITE"); p.path("M20,8 H36 L31,34 H20Z", "INK"); p.path("M31,15 L27,31", "WHITE", 0); p.line(32, 16, 29, 30, 2, "WHITE")
    p.rect(46, 14, 62, 32, "ORANGE", 0, 2); p.rect(49, 18, 53, 26, "INK"); p.rect(55, 18, 59, 26, "INK"); p.rect(68, 17, 82, 25, "INK", 1); p.path("M77,18 h2.5 L76.5,24 h-2.5Z", "WHITE")
    p.unclip(); p.path(d, w=2)

BIG = ((1.45, 62), (1.18, 88))
TRAINS = {
    "tram-manchester-m5000":   (m5000,         "Manchester",    "BLUE",   "WHITE",  *BIG, 30, 1452),
    "tram-sheffield-supertram": (supertram,    "Sheffield",     "YELLOW", "INK",    *BIG, 30, 1232),
    "class399-sheffield":      (class399,      "Rotherham",     "CREAM",  "BLUE",   *BIG, 30, 1416),
    "tram-west-midlands":      (west_midlands, "Birmingham",    "WHITE",  "INK",    *BIG, 30, 1476),
    "tram-edinburgh":          (edinburgh,     "Edinburgh",     "GREEN",  "WHITE",  *BIG, 30, 1476),
    "tram-nottingham-incentro": (incentro,     "Nottingham",    "CREAM",  "FOREST", *BIG, 30, 1476),
    "tram-nottingham-citadis": (citadis,       "Beeston",       "YELLOW", "INK",    *BIG, 30, 1476),
    "tram-blackpool-flexity":  (flexity2,      "Blackpool",     "PASTEL", "PLUM",   *BIG, 30, 1476),
    "class555-tyne-wear":      (class555,      "Newcastle",     "NAVY",   "YELLOW", *BIG, 0, 1384),
    "glasgow-subway":          (glasgow,       "Glasgow",       "IVORY",  "INK",    (1.70, 50), (1.36, 80), 0, 1106),
}
END = (22, 87)
TOYS = {
    "tram-manchester-m5000": (_toy("ROOF", "YELLOW", "BAND", slope=5, sweep="YELLOW"), *END),
    "tram-sheffield-supertram": (_toy("BLUE", "RED", "ORANGE", slope=4, sweep="RED", top="WHITE"), *END),
    "class399-sheffield": (_toy("BLUE", "RED", "ORANGE", sweep="RED"), *END),
    "tram-west-midlands": (_toy("BLUE", "BLUE", "WHITE", ring="WHITE"), *END),
    "tram-edinburgh": (_toy("WHITE", "WHITE", "INK", top="RED"), *END),
    "tram-nottingham-incentro": (_toy("WHITE", "GREEN", "WHITE", slope=5, top="GREEN"), *END),
    "tram-nottingham-citadis": (_toy("WHITE", "GREEN", "WHITE", slope=12, top="GREEN", sweep="GREEN"), *END),
    "tram-blackpool-flexity": (_toy("WHITE", "PLUM", "WHITE", slope=6, sweep="PLUM"), *END),
    "class555-tyne-wear": (toy_555, *END),
    "glasgow-subway": (toy_glasgow, *END),
}
