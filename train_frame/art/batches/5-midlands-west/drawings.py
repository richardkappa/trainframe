"""Batch 5: Midlands, Wales and the West. 21 drawings. 1 unit = 1 cm, rail top at y = 384.

Class 150 and 153 are in shapes/sprinter.py, Class 196 and 197 in shapes/civity.py. The Class 158, the D-Train and the FLIRT are here:
Batch 2 has the same families. After the merge, one shape for each family is sufficient.
"""
import trains as T
from icons import WB, WT, Y0, Y1, _door, _window
from shapes import turbostar as turbo
from shapes.aventra import CUT as AVENTRA_CUT, aventra
from shapes.civity import CUT as CIVITY_CUT, civity
from shapes.sprinter import CUT150, CUT153, class150, class153
from trainart import C, Pen

def _curve(p, d, ink, w): p.o.append(f'<path d="{d}" fill="none" stroke="{C[ink]}" stroke-width="{w}" stroke-linejoin="round"/>')
def _pod(p, x, w=300, ink="STEEL", y=8): p.path(f"M{x},{y} L{x+12},{y-14} H{x+w} L{x+w+12},{y}Z", ink, 6)
def _panto(p, x, y=8):
    p.rect(x-60, y-10, x+110, y+4, "STEEL", 3, 6); p.line(x, y-10, x+88, y-28, 7); p.line(x+88, y-28, x+10, y-46, 7); p.line(x-34, y-46, x+54, y-46, 9)
def _door1(p, x, ink, w=92, y0=66, y1=278, button=True):
    """One door leaf with a window and a yellow step."""
    p.rect(x, y0, x+w, y1, ink, 6, 5); p.glass(x+w/2-24, y0+24, x+w/2+24, 184, 8, 5); p.rect(x-2, y1-3, x+w+2, y1+3, "YELLOW", 0, 3)
    if button: p.button(x+w+14, 130)
def _slash(p, x, y0=44, y1=290, inks=(("PALE", 0, 58), ("PALE", 82, 106))):
    """Sloping stripes of East Midlands Railway."""
    s = (y1-y0)*.4
    for ink, a, b in inks: p.path(f"M{x+a+s:g},{y0} H{x+b+s:g} L{x+b:g},{y1} H{x+a:g}Z", ink)

# ---- Class 158: rounded cab with a gangway, double doors near the two ends of the car -----------------------------------
CAB158 = ("M2257,10 L190,10 C146,11 112,24 94,50 Q80,74 74,118 L58,236 V318 Q58,334 72,338 H160 L184,292 H2257Z")
CUT158 = (0, 2304)
def class158(body, cab, door, front="YELLOW", roof="STEEL", band="BAND", line=None, low=None, detail="INK", paint=None):
    p = Pen(); p.rail(); p.path("M180,272 H2257 V298 H180Z", "INK")
    p.box(650, 780, 350, "vent"); p.box(796, 1050, 356, "louvre"); p.box(1066, 1180, 356, "fan"); p.tank(1200, 1260); p.box(1276, 1480, 350, "panels"); p.box(1496, 1650, 344, "louvre")
    p.bogie(290, 550); p.bogie(1850, 2110); p.coupler(); p.rect(34, 54, 90, 266, "STEEL", 5, 8)
    for x in (48, 61): p.line(x, 58, x, 262, 4)
    p.path(CAB158, body, 12); p.clip(CAB158)
    if low: p.rect(20, 246, 2270, 292, low)
    if cab: p.path("M20,-5 H276 V350 H20Z", cab)
    if paint: paint(p)
    p.rect(150, 0, 2270, 44, roof)
    if line: p.rect(150, 44, 2270, 52, line)
    p.path("M20,0 H168 C140,18 126,36 120,62 L104,190 H20Z", "INK"); p.path("M20,190 H104 L100,290 H20Z", front); p.rect(20, 290, 190, 350, "BAND")
    p.path("M168,10 C140,20 126,36 120,62 L104,190 L100,290", w=4); p.unclip()
    p.circ(80, 232, 9, "WHITE", 5); p.path(CAB158, w=9); p.line(150, 44, 2257, 44, 4)
    p.path("M142,86 H194 V176 H128Z", "GLASS", 6); p.path("M156,90 h12 l-12,82 h-12Z", "SHINE")
    p.rect(212, 66, 272, 274, cab or body, 3, 4.5); p.glass(224, 88, 260, 174, 4, 5); p.rect(219, 200, 225, 220, detail, 2)
    p.rect(488, 90, 1812, 190, band, 10)
    for i in range(7):
        a = 502+i*186
        if i == 1: p.display(a, 100, a+170, 180)
        else: p.glass(a, 100, a+170, 180, 10)
    for x in (306, 1850): p.doors(x, 146, door, 64, 274, None, (88, 190), 38, 17); p.button(x+154, 126)
    p.rect(2040, 90, 2210, 190, band, 10); p.glass(2054, 100, 2196, 180, 10)
    p.rect(1130, 58, 1143, 74, "ORANGE", 2, 3); p.line(184, 281, 2257, 281, 6)
    for x in (420, 980, 1540): _pod(p, x, 260, y=6)
    p.bellows(2257, 46, 34, 278)
    if T.FOLLOW:
        p.path("M2303,10 H3000 V286 H2303Z", body, 9); p.rect(2308, 15, 3000, 44, roof)
        if line: p.rect(2308, 44, 3000, 52, line)
        if low: p.rect(2308, 246, 3000, 281, low)
        p.rect(2380, 90, 3000, 190, band, 10)
        for i in range(3): p.glass(2394+i*186, 100, 2564+i*186, 180, 10)
    return "".join(p.o)

def class158_emr(): return class158("PLUM", None, "PALE", roof="BAND", detail="SHINE", paint=lambda p: (_slash(p, 470), p.rect(690, 246, 2270, 256, "PALE")))
def class158_gwr(): return class158("FOREST", None, "SHINE", roof="BAND", detail="SHINE", paint=lambda p: p.rect(276, 236, 2270, 246, "WHITE"))
def class158_tfw(): return class158("WHITE", "RED", "RED", low="ROOF", detail="WHITE")

# ---- Class 170 and 172 ------------------------------------------------------------------------------------------------------
def class170_emr():
    return turbo.turbostar(body="PLUM", door="PALE", roof="BAND", detail="WHITE", cab_side="INK",
                           paint=lambda p: (_slash(p, 520, 60, 275), p.rect(880, 246, 2430, 256, "PALE")))

def _wmr(p): p.rect(2342, 40, 2430, 280, "ORANGE")                       # orange end of the car
def class172_0(): return turbo.turbostar(body="PLUM", cab="ORANGE", door="ORANGE", front="ORANGE", paint=_wmr)

CAB172 = ("M2414,10 L186,10 C146,12 112,20 96,34 Q84,44 82,64 L68,204 Q62,234 62,262 V318 Q62,336 76,342 L92,348 H160 L192,292 H262 L276,272 H2414Z")
def class172():
    """The same car as the 172/0, with a flat front and a gangway."""
    q = Pen(); q.rail(); rail = q.o[0]; T._star_gangway(q)
    return class172_0().replace(turbo.CAB, CAB172).replace(rail, "".join(q.o), 1)

# ---- Class 196, 197 and 730 ---------------------------------------------------------------------------------------------------
def class196(): return civity(body="PLUM", cab="ORANGE", door="ORANGE", front="ORANGE", end="ORANGE")
def class197(): return civity(body="WHITE", cab="RED", door="RED", front="YELLOW", band="BAND", low="ROOF", detail="WHITE")
def class730():
    return aventra(body="PLUM", band=None, edge="ORANGE", door="ORANGE", cab="ORANGE", cab_door="ORANGE", skirt="BAND", roof="STEEL",
                   paint=lambda p: p.rect(2130, 46, 2210, 290, "ORANGE"))

# ---- Class 139: one very small car with two axles --------------------------------------------------------------------------------
def class139():
    B = "M112,64 H928 Q962,66 970,100 L982,214 V306 Q982,318 970,318 H70 Q58,318 58,306 V214 L70,100 Q78,66 112,64Z"
    p = Pen(); p.rail(20)
    for x in (270, 770): p.circ(x, 353, 31, "INK"); p.circ(x, 353, 21, "STEEL"); p.circ(x, 353, 9, "SHINE", 4)
    p.path("M190,306 H850 V338 H810 L796,350 H744 L730,338 H310 L296,350 H244 L230,338 H190Z", "STEEL", 6)
    p.box(400, 640, 356, "panels", 316)
    p.path(B, "PLUM", 12); p.clip(B); p.rect(40, 50, 1000, 92, "STEEL")
    for a, b in ((40, 190), (850, 1000)): p.rect(a, 92, b, 330, "ORANGE")
    for s in (1, -1):
        x = (lambda v: v) if s > 0 else (lambda v: 1040-v)
        p.path(f"M{x(40)},92 H{x(104)} L{x(90)},216 H{x(40)}Z", "INK"); p.path(f"M{x(72)},106 H{x(88)} L{x(80)},206 H{x(64)}Z", "GLASS")
        p.path(f"M{x(104)},92 L{x(90)},216 V320", w=4)
    p.rect(40, 300, 1000, 320, "BAND"); p.unclip()
    p.circ(76, 262, 9, "WHITE", 5); p.circ(964, 262, 9, "RED", 5); p.path(B, w=9); p.line(72, 92, 968, 92, 5)
    for a, b in ((118, 178), (862, 922)): p.glass(a, 112, b, 206, 6, 6)
    for a, b in ((212, 316), (332, 432), (610, 710), (726, 830)): p.glass(a, 112, b, 206, 10, 6)
    p.doors(448, 146, "ORANGE", 100, 304, None, (118, 226), 40, 16); p.button(420, 226)
    p.rect(330, 50, 700, 66, "STEEL", 5, 6); p.line(350, 58, 680, 58, 3)
    return "".join(p.o)

# ---- Class 150 and 153 --------------------------------------------------------------------------------------------------------------
def class150_gwr(): return class150("FOREST", None, "SHINE", roof="BAND", detail="SHINE", paint=lambda p: p.rect(286, 236, 1990, 246, "WHITE"))
def class150_tfw(): return class150("WHITE", "RED", "RED", low="ROOF", detail="WHITE")
def class150_lnr():
    def paint(p): p.path("M280,-5 H500 L380,300 H280Z", "FOREST"); p.path("M500,-5 H560 L440,300 H380Z", "LEAF")
    return class150("ROOF", "FOREST", "LEAF", roof="STEEL", gangway=False, detail="WHITE", paint=paint)
def class153_tfw(): return class153("WHITE", "RED", "RED", low="ROOF", detail="WHITE")

# ---- Class 175 -------------------------------------------------------------------------------------------------------------------------
CAB175 = ("M2371,12 L330,12 C250,13 204,34 172,78 L104,190 C76,226 60,250 58,280 V318 Q58,334 76,338 L104,344 H192 L220,292 H2371Z")
def class175():
    p = Pen(); p.rail(); p.path("M216,278 H2371 V304 H216Z", "INK")
    p.box(690, 850, 350, "louvre"); p.box(866, 1160, 358, "panels"); p.box(1176, 1296, 358, "fan"); p.box(1312, 1470, 352, "vent"); p.box(1486, 1680, 348, "panels")
    p.bogie(330, 590); p.bogie(1880, 2140); p.coupler(); p.path(CAB175, "FOREST", 12); p.clip(CAB175)
    p.rect(300, 234, 2380, 244, "WHITE"); p.rect(280, 0, 2380, 42, "BAND")
    p.path("M20,0 H322 C262,20 232,44 210,80 L138,196 L20,212Z", "INK"); p.path("M20,206 L138,194 C152,230 150,270 136,304 H20Z", "YELLOW"); p.rect(20, 304, 260, 350, "BAND")
    p.path("M190,84 C212,54 236,36 268,28 L226,72 L146,184 H118Z", "GLASS"); p.path("M212,64 L236,46 L140,184 H126Z", "SHINE"); p.unclip()
    _curve(p, "M138,194 C152,230 150,270 136,304", "INK", 4); p.path("M88,218 L128,210 L134,224 L122,238 H78Z", "INK", 3); p.circ(106, 226, 7, "WHITE"); p.path(CAB175, w=9)
    p.path("M264,96 Q270,88 280,88 H322 V178 H232 Q224,178 228,168Z", "GLASS", 6); p.path("M286,92 h14 l-26,82 h-14Z", "SHINE")
    _door1(p, 372, "SHINE", 100); _door1(p, 2200, "SHINE", 100, button=False); p.button(2166, 130)
    for i in range(8): x = 530+i*200; p.glass(x, 98, x+168, 186, 14, 6)
    p.rect(1300, 60, 1313, 76, "ORANGE", 2, 3); p.line(220, 283, 2371, 283, 6)
    for x in (620, 1140, 1660): _pod(p, x, 320)
    p.bellows(2371, 46, 34, 288)
    if T.FOLLOW:
        p.path("M2417,12 H3100 V292 H2417Z", "FOREST", 9); p.rect(2422, 17, 3100, 42, "BAND"); p.rect(2422, 234, 3100, 244, "WHITE")
        for i in range(3): p.glass(2600+i*200, 98, 2768+i*200, 186, 14, 6)
    return "".join(p.o)

# ---- Class 230: a rebuilt Underground car --------------------------------------------------------------------------------------------------
CAB230 = ("M1865,20 L132,20 Q96,22 90,54 L66,210 Q60,240 60,262 V316 Q60,332 74,334 H170 L192,292 H1865Z")
CUT230 = (0, 1912)
def dtrain(body, cab, door, front, roof="STEEL", band=None, low=None, line=None, diesel=True, detail="INK"):
    p = Pen(); p.rail(); p.path("M186,274 H1865 V300 H186Z", "INK")
    if diesel: p.box(560, 760, 350, "louvre"); p.box(776, 960, 350, "louvre"); p.box(976, 1080, 350, "fan"); p.box(1096, 1290, 344, "panels")
    else: p.box(540, 780, 350, "panels"); p.box(796, 1036, 350, "panels"); p.box(1052, 1290, 350, "panels")         # batteries
    p.bogie(250, 480, 42); p.bogie(1400, 1630, 42); p.coupler(); p.path(CAB230, body, 12); p.clip(CAB230)
    if low: p.rect(20, 244, 1880, 292, low)
    if cab: p.path("M20,0 H278 V340 H20Z", cab)
    if line: p.rect(278, 234, 1880, 244, line)
    p.rect(40, 0, 1880, 58, roof); p.path("M20,58 H112 L90,206 H20Z", "INK"); p.path("M20,206 H90 L84,292 H20Z", front); p.rect(20, 292, 200, 350, "BAND")
    p.path("M112,58 L90,206 L84,292", w=4); p.unclip()
    p.circ(76, 240, 9, "WHITE", 5); p.path(CAB230, w=9); p.line(92, 58, 1865, 58, 4)
    p.path("M132,86 H178 V186 H118Z", "GLASS", 6); p.path("M144,90 h11 l-12,92 h-12Z", "SHINE")
    p.rect(196, 74, 268, 274, cab or body, 3, 4.5); p.glass(212, 92, 252, 182, 4, 5); p.rect(204, 204, 210, 224, detail, 2)
    if band: p.rect(300, 86, 1840, 200, band)
    for a, b in ((312, 440), (456, 584), (732, 846), (862, 976), (992, 1106), (1258, 1394), (1412, 1548), (1566, 1702), (1720, 1826)): p.glass(a, 98, b, 188, 14, 0 if band else 6)
    for x in (600, 1122): _door1(p, x, door, 113, 72, 276, button=False); p.button(x+49, 200)
    p.line(192, 281, 1865, 281, 6)
    for x in (360, 820, 1280): p.path(f"M{x},16 L{x+12},4 H{x+300} L{x+312},16Z", roof, 5)
    p.bellows(1865, 46, 40, 278)
    if T.FOLLOW:
        p.path("M1911,20 H2800 V288 H1911Z", body, 9); p.rect(1916, 25, 2800, 58, roof)
        if low: p.rect(1916, 244, 2800, 283, low)
        if line: p.rect(1916, 234, 2800, 244, line)
        if band: p.rect(1960, 86, 2800, 200, band)
        for i in range(4): p.glass(1974+i*146, 98, 2104+i*146, 188, 14, 0 if band else 6)
    return "".join(p.o)

def class230_tfw(): return dtrain("WHITE", "RED", "RED", "YELLOW", low="ROOF", band="BAND", detail="WHITE")
def class230_gwr(): return dtrain("FOREST", None, "SHINE", "YELLOW", roof="BAND", line="WHITE", diesel=False, detail="SHINE")

# ---- FLIRT: Class 231 and 756. Two cars stand on one bogie ------------------------------------------------------------------------------------
CABF = ("M1860,10 L300,10 C234,11 192,32 164,72 L98,190 C74,228 60,254 58,284 V322 Q58,338 74,342 H196 L220,298 H1860Z")
CUTF = (0, 2066)
def flirt(doors, windows, panto=False, power=False):
    """doors: left end of each door, 146 wide. panto: a pantograph on the roof of the second car.
    power: the second vehicle is the short engine car, and it stands on the wheels that it shares with the cars next to it."""
    p = Pen(); p.rail(); p.path("M216,280 H2060 V306 H216Z", "INK")
    p.box(640, 900, 350, "panels"); p.box(916, 1160, 344, "louvre"); p.box(1176, 1460, 350, "panels")
    p.bogie(310, 580, 43); p.bogie(1742, 2012, 40); p.path(CABF, "WHITE", 12); p.clip(CABF)
    p.path("M20,-5 H420 L350,310 H20Z", "RED"); p.rect(440, 84, 1870, 198, "BAND"); p.rect(360, 250, 1870, 300, "ROOF"); p.rect(270, 0, 1870, 42, "STEEL")
    p.path("M20,0 H300 C246,18 222,42 204,78 L142,196 L20,214Z", "INK"); p.path("M20,206 L142,194 C150,228 146,268 134,304 H20Z", "RED"); p.rect(20, 304, 270, 350, "BAND")
    p.path("M184,82 C204,50 226,34 256,26 L216,72 L148,184 H124Z", "GLASS"); p.path("M204,62 L226,42 L142,184 H130Z", "SHINE"); p.unclip()
    _curve(p, "M142,194 C150,228 146,268 134,304", "INK", 4); p.path("M90,214 L132,206 L138,218 L118,234 H78Z", "WHITE", 5); p.path(CABF, w=9)
    p.path("M258,94 Q264,86 274,86 H312 V180 H226 Q218,180 222,170Z", "GLASS", 6); p.path("M280,90 h13 l-24,86 h-13Z", "SHINE")
    for a, b in windows: p.glass(a, 96, b, 188, 14)
    for x in doors: p.doors(x, 146, "RED", 62, 282, None, (86, 196), 40, 15); p.button(x+154, 126)
    p.line(220, 288, 1860, 288, 6)
    for x in (560, 1060, 1500): _pod(p, x, 260)
    p.bellows(1860, 34, 30, 290)
    if T.FOLLOW:
        x = 1894
        if power:
            w = 560; p.path(f"M{x+130},280 H{x+w-130} V312 H{x+130}Z", "INK"); p.path(f"M{x},10 H{x+w} V298 H{x}Z", "WHITE", 9); p.rect(x+5, 15, x+w-5, 42, "STEEL"); p.rect(x+5, 250, x+w-5, 292, "ROOF")
            for q in (70, 300):                                                                                    # air grilles of the engines
                p.rect(x+q, 66, x+q+190, 236, "STEEL", 6, 6)
                for y in range(84, 232, 18): p.line(x+q+14, y, x+q+176, y, 5)
            _pod(p, x+60, 180); _pod(p, x+320, 180); p.bellows(x+w, 34, 30, 290); x += w+34; p.bogie(x-152, x+118, 40)
        p.path(f"M{x},10 H{x+1106} V298 H{x}Z", "WHITE", 9); p.rect(x+5, 15, x+1106, 42, "STEEL"); p.rect(x+5, 250, x+1106, 292, "ROOF"); p.rect(x+56, 84, x+1106, 198, "BAND")
        for i in range(4): p.glass(x+72+i*166, 96, x+222+i*166, 188, 14)
        if panto: _panto(p, 2000)
    return "".join(p.o)

def class231(): return flirt((1090,), ((456, 600), (616, 760), (776, 920), (936, 1076), (1286, 1424), (1440, 1590), (1606, 1756)), power=True)
def class756(): return flirt((650, 1390), ((456, 540), (552, 636), (846, 1006), (1022, 1182), (1198, 1376), (1586, 1740)), panto=True)

# ---- Class 398: tram-train ------------------------------------------------------------------------------------------------------------------------
CAB398 = ("M1500,16 L330,16 C260,18 218,44 186,92 L104,226 Q74,264 70,290 V330 Q70,346 86,348 H196 L214,316 H480 L498,348 H1500Z")
CUT398 = (0, 1660)
def class398():
    p = Pen(); p.rail(); p.path("M200,300 H1640 V322 H200Z", "INK"); p.bogie(262, 432, 37); p.bogie(1430, 1600, 37)
    p.path(CAB398, "WHITE", 12); p.clip(CAB398); p.rect(300, 0, 1510, 44, "STEEL"); p.path("M20,-5 H480 L400,360 H20Z", "RED")
    p.rect(500, 74, 1510, 212, "INK"); p.rect(410, 290, 1510, 350, "BAND")
    p.path("M20,0 H348 C284,24 250,56 228,96 L152,222 L20,240Z", "INK"); p.path("M20,312 H220 V350 H20Z", "BAND")
    p.path("M206,104 C230,66 258,44 292,34 L240,92 L158,212 H128Z", "GLASS"); p.path("M230,82 L256,58 L152,212 H138Z", "SHINE"); p.unclip()
    p.path("M100,248 L150,238 L156,250 L132,268 H86Z", "WHITE", 5); p.path(CAB398, w=9)
    p.path("M286,100 Q292,92 302,92 H380 V204 H240 Q230,204 236,192Z", "GLASS", 6); p.path("M320,96 h18 l-34,104 h-18Z", "SHINE")
    for a, b in ((520, 700), (718, 850), (1070, 1200), (1218, 1470)): p.glass(a, 88, b, 200, 12)
    p.doors(880, 150, "RED", 62, 326, None, (84, 236), 44, 14); p.button(1042, 214)
    _pod(p, 620, 300, y=14); _panto(p, 1200, 14); p.bellows(1500, 36, 34, 326)
    if T.FOLLOW:
        p.path("M1536,16 H2600 V336 H1536Z", "WHITE", 9); p.rect(1541, 21, 2600, 44, "STEEL"); p.rect(1541, 74, 2600, 212, "INK"); p.rect(1541, 290, 2600, 331, "BAND")
        for a, b in ((1560, 1730), (1750, 1880)): p.glass(a, 88, b, 200, 12)
        p.doors(1910, 150, "RED", 62, 326, None, (84, 236), 44, 14)
    return "".join(p.o)

# ---- Class 67 and a Mark 4 coach ------------------------------------------------------------------------------------------------------------------------
CAB67 = ("M210,14 H1770 L1826,30 L1900,178 L1918,214 V304 H62 V214 L80,178 L154,30Z")
def class67(body="BAND", roof="STEEL", low="RED", nose="RED", follow=None, rail=True):
    end = 1980; p = Pen(); rail and p.rail(); p.path(f"M90,288 H{end-90} V314 H90Z", "INK")
    p.box(740, 1240, 364); p.line(752, 324, 1228, 324, 4); p.bogie(260, 540, 48); p.bogie(1440, 1720, 48)
    for s in (0, 1):
        x = (lambda v: end-v) if s else (lambda v: v); q = lambda a, b: sorted((x(a), x(b)))
        a, b = q(28, 62); p.rect(a, 272, b, 304, "INK", 2, 6); a, b = q(8, 28); p.rect(a, 280, b, 294, "STEEL", 2, 5); a, b = q(-2, 8); p.rect(a, 264, b, 308, "ROOF", 4, 5)
    if T.FOLLOW if follow is None else follow:                                                                                                           # coach
        x = end+26; p.link(x-50, x+30, 287); p.bogie(x+190, x+450); p.path(f"M{x+20},278 H{x+1500} V302 H{x+20}Z", "INK"); p.path(f"M{x},30 Q{x},12 {x+18},12 H{x+1500} V292 H{x}Z", "BAND", 9)
        p.rect(x+5, 17, x+1500, 46, "STEEL"); p.rect(x+5, 246, x+1500, 288, "RED"); _door1(p, x+40, "RED", 88)
        for i in range(5): p.glass(x+190+i*190, 98, x+330+i*190, 184, 12, 6)
    p.path(CAB67, body, 12); p.clip(CAB67); p.rect(0, 0, end, 54, roof); p.rect(0, 246, end, 306, low)
    for s in (0, 1):
        x = (lambda v: end-v) if s else (lambda v: v)
        p.path(f"M{x(40)},0 H{x(520)} L{x(400)},310 H{x(40)}Z", nose); p.path(f"M{x(40)},40 H{x(196)} L{x(116)},184 H{x(40)}Z", "INK"); p.path(f"M{x(40)},196 H{x(116)} V280 H{x(40)}Z", "YELLOW")
    p.unclip(); p.path(CAB67, w=9); p.path("M152,52 H180 L110,172 H90Z", "GLASS"); p.path("M166,52 h10 l-68,120 h-10Z", "SHINE"); p.circ(92, 230, 9, "WHITE", 4)
    for s in (0, 1):
        x = (lambda v: end-v) if s else (lambda v: v); q = lambda a, b: sorted((x(a), x(b)))
        p.path(f"M{x(236)},82 H{x(296)} V166 H{x(196)}Z", "GLASS", 6); a, b = q(318, 396); p.rect(a, 72, b, 290, nose, 4, 5); a, b = q(334, 380); p.glass(a, 90, b, 160, 4, 5)
        for v in (307, 408): p.line(x(v), 180, x(v), 272, 5, "ROOF")
    for a, b in ((560, 760), (790, 990), (1220, 1420)):
        p.rect(a, 72, b, 226, "STEEL", 4, 6)
        for i in range(1, 10): y = 72+15.4*i; p.line(a+10, y, b-10, y, 4)
    p.line(1105, 58, 1105, 290, 4); p.line(70, 292, end-70, 292, 6)
    for a, b in ((560, 860), (980, 1400)): p.path(f"M{a},14 L{a+12},0 H{b} L{b+12},14Z", "STEEL", 6)
    return "".join(p.o)

# ---- small toy trains, 108 x 44 ----------------------------------------------------------------------------------------------------------------------------
SHAPE = {"flat": f"M87,{Y0} H30 Q23,{Y0} 23,9 V{Y1} H87Z", "round": f"M87,{Y0} H38 Q30,{Y0} 28,8 L23,24 V{Y1} H87Z",
         "slope": f"M87,{Y0} H46 Q37,{Y0} 32,9 L23,24 V{Y1} H87Z"}
SCREEN = {"flat": "M20,7 H28 V21 H20Z", "round": "M20,0 H36 L28,20 H20Z", "slope": "M20,0 H44 L30,20 H20Z"}
def toy(p, shape, body, door, front, cab=None, low=None, line=None, win="INK", gangway=False, rear=(), band=None, single=False):
    if gangway: p.rect(19, 8, 27, 30, "INK", 1)
    d = SHAPE[shape]; p.clip(d); p.rect(20, Y0, 107, Y1, body)
    if cab: p.rect(20, Y0, 44, Y1, cab)
    if low: p.rect(44, 27, 107, Y1, low)
    for q, ink in rear: p.path(q, ink)
    if band: p.rect(44, 9, 107, 23, band)
    p.rect(26, Y0, 107, 6, "BAND")
    if line: p.rect(32, 25, 107, 28, line)
    p.path(SCREEN[shape], "INK"); p.path(f"M20,20 H29 L28,{Y1} H20Z", front)
    p.rect(38 if shape == "slope" else 33, WT, 43, WB, "INK" if (cab or body) == "ORANGE" else "WHITE", 1)
    if single:
        for a in (47, 72): p.rect(a, 7, a+11, 32, door, 0, 2); p.rect(a+3.5, WT, a+7.5, WB, "INK")
        p.rect(61, WT, 69, WB, win, 1)
    else:
        _door(p, 47, door, 7)
        if win == "INK": _window(p, 68, 82)
        else: p.rect(68, WT, 82, WB, win, 1)
    p.unclip(); p.path(d, w=2)

def _tfw(shape, front="YELLOW", **k): return lambda p: toy(p, shape, "WHITE", "RED", front, cab="RED", low="STEEL", **k)
def _gwr(shape, **k): return lambda p: toy(p, shape, "FOREST", "WHITE", "YELLOW", line="WHITE", win="WHITE", **k)
def _wm(shape, **k): return lambda p: toy(p, shape, "PLUM", "ORANGE", "ORANGE", cab="ORANGE", win="WHITE", rear=[("M84,0 H90 V40 H84Z", "ORANGE")], **k)
def _em(**k): return lambda p: toy(p, "round", "PLUM", "WHITE", "YELLOW", win="WHITE", line="WHITE", **k)

def toy_139(p):
    d = f"M80,8 H34 Q28,8 27,14 L25,24 V{Y1} H89 V24 L87,14 Q86,8 80,8Z"
    p.clip(d); p.rect(20, 0, 107, Y1, "PLUM"); p.rect(20, 0, 36, Y1, "ORANGE"); p.rect(78, 0, 95, Y1, "ORANGE"); p.rect(20, 0, 107, 11, "BAND")
    p.rect(39, 14, 46, 23, "WHITE", 1); p.rect(68, 14, 75, 23, "WHITE", 1); p.rect(29, 14, 34, 23, "INK", 1); p.rect(80, 14, 85, 23, "INK", 1)
    p.rect(49, 11, 65, 32, "ORANGE", 0, 2); p.rect(52, 14, 56, 23, "INK"); p.rect(58, 14, 62, 23, "INK"); p.unclip(); p.path(d, w=2)

def toy_67(p):
    d = f"M80,{Y0+2} H34 L23,20 V{Y1} H91 V20Z"
    p.clip(d); p.rect(20, 0, 107, Y1, "BAND"); p.rect(20, 25, 107, Y1, "RED"); p.path("M20,0 H52 L46,40 H20Z M94,0 H76 L82,40 H94Z", "RED"); p.rect(20, 0, 107, 8, "BAND")
    p.path("M20,8 H33 L27,20 H20Z", "INK"); p.rect(20, 21, 28, Y1, "YELLOW"); p.unclip(); p.path(d, w=2); p.rect(36, WT, 43, WB, "WHITE", 1)
    for x in (56, 61, 66, 71): p.line(x, 12, x, 21, 2, "WHITE")

P15, P14 = (1.45, 62), (1.42, 62)
TRAINS = {   # folder: (function, title, background, title ink, portrait (scale, x), landscape (scale, x), cut-out x0, x1)
    "class158-emr":           (class158_emr, "Norwich", "CREAM", "INK", P15, (1.16, 88), *CUT158),
    "class170-emr":           (class170_emr, "Skegness", "PASTEL", "PLUM", P15, (1.08, 90), *turbo.CUT),
    "class172-west-midlands": (class172, "Worcester", "WHITE", "PLUM", P15, (1.08, 90), *turbo.CUT),
    "class172-0-west-midlands": (class172_0, "Leamington", "CREAM", "PLUM", P15, (1.08, 90), *turbo.CUT),
    "class196-west-midlands": (class196, "Shrewsbury", "IVORY", "INK", P15, (1.14, 88), *CIVITY_CUT),
    "class730-west-midlands": (class730, "Birmingham", "PASTEL", "PLUM", (1.46, 64), (1.16, 90), *AVENTRA_CUT),
    "class139-west-midlands": (class139, "Stourbridge", "CREAM", "PLUM", (1.08, 40), (1.36, 252), 20, 1020),
    "class150-gwr":           (class150_gwr, "Looe", "YELLOW", "FOREST", P15, (1.30, 88), *CUT150),
    "class150-london-northwestern": (class150_lnr, "Bletchley", "CREAM", "FOREST", P15, (1.30, 88), *CUT150),
    "class150-tfw":           (class150_tfw, "Cardiff Bay", "PASTEL", "INK", P15, (1.30, 88), *CUT150),
    "class158-gwr":           (class158_gwr, "Barnstaple", "IVORY", "FOREST", P15, (1.16, 88), *CUT158),
    "class158-tfw":           (class158_tfw, "Aberystwyth", "GREEN", "WHITE", P15, (1.16, 88), *CUT158),
    "class175-gwr":           (class175, "Truro", "PASTEL", "FOREST", P14, (1.10, 88), 0, 2419),
    "class230-tfw":           (class230_tfw, "Wrexham", "FOREST", "WHITE", P15, (1.30, 88), *CUT230),
    "class230-gwr":           (class230_gwr, "Greenford", "WHITE", "FOREST", P15, (1.30, 88), *CUT230),
    "class153-tfw":           (class153_tfw, "Llandrindod", "YELLOW", "INK", P15, (.75, 74), *CUT153),
    "class197-tfw":           (class197, "Llandudno", "BLUE", "WHITE", P15, (1.14, 88), *CIVITY_CUT),
    "class231-tfw":           (class231, "Barry Island", "YELLOW", "INK", P14, (1.20, 88), *CUTF),
    "class756-tfw":           (class756, "Merthyr", "WHITE", "RED", P14, (.88, 88), *CUTF),
    "class398-tfw":           (class398, "Pontypridd", "CREAM", "INK", P15, (1.20, 88), *CUT398),
    "class67-tfw":            (class67, "Cardiff", "ROOF", "INK", (1.40, 84), (1.02, 88), -6, 1988),
}
END = (22, 87)
TOYS = {
    "class158-emr":           (_em(gangway=True), *END),
    "class170-emr":           (_em(rear=[("M66,0 H72 L64,34 H58Z", "WHITE")]), *END),
    "class172-west-midlands": (_wm("round", gangway=True), *END),
    "class172-0-west-midlands": (_wm("round"), *END),
    "class196-west-midlands": (_wm("slope", gangway=True), *END),
    "class730-west-midlands": (_wm("slope"), *END),
    "class139-west-midlands": (toy_139, 24, 90, (40, 74)),
    "class150-gwr":           (_gwr("flat", gangway=True), *END),
    "class150-london-northwestern": (lambda p: toy(p, "flat", "WHITE", "LEAF", "YELLOW", cab="GREEN"), *END),
    "class150-tfw":           (_tfw("flat", gangway=True), *END),
    "class158-gwr":           (_gwr("round", gangway=True), *END),
    "class158-tfw":           (_tfw("round", gangway=True), *END),
    "class175-gwr":           (_gwr("slope", single=True), *END),
    "class230-tfw":           (_tfw("flat", single=True), *END),
    "class230-gwr":           (_gwr("flat", single=True), *END),
    "class153-tfw":           (_tfw("flat", gangway=True, single=True), *END),
    "class197-tfw":           (_tfw("round", gangway=True, band="INK"), *END),
    "class231-tfw":           (_tfw("slope", front="RED", band="INK"), *END),
    "class756-tfw":           (_tfw("slope", front="RED"), *END),
    "class398-tfw":           (_tfw("slope", front="BAND", band="INK"), *END),
    "class67-tfw":            (toy_67, 22, 91),
}
