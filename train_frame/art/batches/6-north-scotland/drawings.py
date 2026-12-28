"""Batch 6: North of England and Scotland. 19 drawings. 1 unit = 1 cm, rail top at y = 384.

New shapes: HST power car, 318, 320, 769, 323, 333, 334, 380, 385, 777. They share emu(). The other drawings use shapes/ and trains.py.
Liveries: _north() is Northern (dark blue front, then white, three dots), _saltire() is ScotRail (blue, white dots as the flag).
"""
import trains as T
from icons import WB, WT, Y0, Y1, _door, _window, civity
from shapes import turbostar as turbo
from shapes.sprinter import CUT150, CUT153, class150, class153
from shapes.sprinter158 import CUT as CUT158, sprinter158
from trainart import Pen

def _pod(p, x, w=300, ink="STEEL", y=8): p.path(f"M{x},{y} L{x+12},{y-14} H{x+w} L{x+w+12},{y}Z", ink, 6)
def _panto(p, x, y=8):
    p.rect(x-60, y-10, x+110, y+4, "STEEL", 3, 6); p.line(x, y-10, x+88, y-28, 7); p.line(x+88, y-28, x+10, y-46, 7); p.line(x-34, y-46, x+54, y-46, 9)

# ---- the two liveries -----------------------------------------------------------------------------------------------
def _north(p, x, y1=300, dots=None):
    """Northern: dark blue to about x, then white. dots: x of the three small dots, or None."""
    p.path(f"M20,-5 H{x+40} L{x-40},{y1} H20Z", "MIDNIGHT")
    if dots:
        for i, (ink, r) in enumerate((("SKY", 15), ("YELLOW", 12), ("ROSE", 9))): p.circ(dots+i*36, 236, r, ink)

def _saltire(p, x, x1=None, x2=None, n=5, y0=58, y1=264, top=22):
    """ScotRail: white dots behind the front as one half of the cross on the flag; the point is at x. Light blue dots from x1 to x2."""
    m = (y0+y1)/2; k = round((y1-y0)/top)
    for j in range(k+1):
        y = y0+(y1-y0)*j/k; a = x+abs(y-m)*.62
        for i in range(n): p.circ(a+i*top, y, round(9.2-i*1.25, 1), "WHITE")
    if x1: _sky(p, x1, x2)

def _sky(p, x1, x2):
    """ScotRail: small light blue dots at the bottom of the side."""
    for j, y in enumerate((216, 238, 260)):
        for i in range(int((x2-x1)/26)): p.circ(x1+i*26+(13 if j % 2 else 0), y, round(9-abs(2*i*26/(x2-x1)-1)*4, 1), "SKY")

# ---- one body for the electric trains ----------------------------------------------------------------------------------
def emu(D, end, body, doors, windows, front, bogies, roof="STEEL", paint=None, band=None, wd=150, r=46, cab=None, lamp=None, line=None,
        door_y=(68, 276), slot=None, before=None, diesel=False, after=None, pods=True, radius=10, low=None, dots=None):
    """D: outline. doors: (left end, ink). windows: (left, right). front(p): the front, cut at the edge of the body.
    cab: (left, right, ink) of the door of the driver. dots: x and number of the white dots on this door. lamp(p), before(p), after(p): more shapes. The pantograph is on the second car."""
    p = Pen(); p.rail(); p.path(f"M200,274 H{end} V300 H200Z", "INK")
    a, b = bogies[0]+bogies[1]/2+100, bogies[2]-bogies[1]/2-100; q = (b-a)/3
    if diesel: p.box(a, a+q-30, 352, "louvre"); p.box(a+q-14, a+1.7*q, 356, "fan"); p.box(a+1.7*q+16, b, 350, "panels")
    else: p.box(a, a+q-40, 346, "panels"); p.box(a+q-20, a+2*q-30, 352, "vent"); p.box(a+2*q-10, b, 342, "panels")
    for c in (bogies[0], bogies[2]): p.bogie(c-bogies[1]/2, c+bogies[1]/2, r)
    if before: before(p)
    p.coupler(); p.path(D, body, 12); p.clip(D)
    if low: p.rect(20, 246, end+10, 300, low)
    if paint: paint(p)
    p.rect(150, -5, end+10, 44, roof)
    if line: p.rect(150, 44, end+10, 51, line)
    front(p); p.unclip()
    if lamp: lamp(p)
    p.path(D, w=9); p.line(210, 44, end, 44, 4)
    if cab:
        x, y, ink = cab; p.rect(x, 66, y, 274, ink, 4, 4.5)
        if dots: _saltire(p, dots[0], n=dots[1])
        p.glass(x+15, 88, y-15, 178, 4, 6); p.rect(x+7, 200, x+13, 220, "INK" if ink == "WHITE" else "WHITE", 2)
    if band: p.rect(band[0], 88, band[1], 198, "BAND", 4)
    for x, y in windows: p.glass(x, 98, y, 188, radius, 0 if band else 6, slot=slot)
    for x, ink in doors:
        p.doors(x, wd, ink, *door_y, None, (90, 192), wd*.27, wd*.115); p.button(x+wd+8, 126)
    x = (doors[0][0]+doors[-1][0]+wd)/2+(200 if len(doors) == 1 else 0); p.rect(x, 60, x+13, 76, "ORANGE", 2, 3); p.line(200, 282, end, 282, 6)
    if pods: _pod(p, 560, 300, roof); _pod(p, end-660, 300, roof)
    if after: after(p)
    p.bellows(end, 46, 40, 286)
    if T.FOLLOW:
        x = end+46; p.path(f"M{x},10 H{x+1400} V290 H{x}Z", body, 9)
        if low: p.rect(x+5, 246, x+1400, 285, low)
        p.rect(x+5, 15, x+1400, 44, roof)
        if line: p.rect(x+5, 44, x+1400, 51, line)
        if band: p.rect(x+50, 88, x+1400, 198, "BAND", 4)
        for i in range(5): p.glass(x+70+i*180, 98, x+226+i*180, 188, radius, 0 if band else 6, slot=slot)
        _panto(p, x+170)
    return "".join(p.o)

def _lamp(p, d, x, y, r=8, ink="INK"): p.path(d, ink, 3); p.circ(x, y, r, "WHITE")

# ---- Class 43: High Speed Train of ScotRail ----------------------------------------------------------------------------
D43 = ("M1770,10 L400,10 C330,11 286,24 252,54 L150,156 C104,180 70,206 60,236 C56,262 62,300 84,330 Q90,340 104,340 H196 L222,296 H1770Z")
def class43():
    p = Pen(); p.rail(); p.path("M214,276 H1770 V302 H214Z", "INK"); p.tank(660, 730, 352); p.box(746, 1130, 356, "panels"); p.box(1146, 1210, 346)
    p.bogie(300, 560, 50); p.bogie(1330, 1590, 50); p.path(D43, "MIDNIGHT", 12); p.clip(D43)
    # the towers and hills of the seven cities: silver behind, dark blue in front
    p.path("M1790,-5 H640 V96 H668 V74 L680,50 L692,74 V120 H730 L748,92 L770,120 H800 V146 H838 L846,104 L858,70 L870,104 L878,146 H910 L960,124 L1010,150 "
           "H1050 V176 H1084 L1096,150 L1108,176 V196 H1160 L1230,170 L1300,206 H1360 V224 H1420 L1500,206 L1580,232 H1790Z", "ROOF")
    p.rect(330, -5, 1790, 44, "BAND")
    p.path("M20,-5 H352 C330,24 308,50 296,84 L226,196 H20Z", "YELLOW"); p.path("M20,196 H230 L214,232 H20Z", "SKY"); p.unclip()
    p.path("M282,38 L312,38 Q318,40 314,50 L264,146 Q260,152 250,152 H172 Q164,150 170,144 L262,52 Q272,42 282,38Z", "GLASS", 7); p.path("M276,54 h20 l-74,90 h-24Z", "SHINE")
    p.path("M78,202 H134 L128,226 H64Z", "INK", 3); p.circ(82, 214, 7, "WHITE"); p.circ(110, 214, 7, "WHITE"); p.path(D43, w=9)
    p.line(340, 44, 1770, 44, 4)
    p.rect(356, 62, 424, 276, "MIDNIGHT", 5, 5); p.glass(370, 82, 410, 160, 5, 5); p.rect(364, 190, 370, 212, "WHITE", 2)
    for y in (180, 212): p.line(438, y, 438, y+22, 4, "WHITE")
    p.rect(1300, 60, 1540, 230, "STEEL", 5, 6)
    for i in range(9): p.line(1312, 78+i*17, 1528, 78+i*17, 4)
    p.rect(1600, 60, 1700, 276, "ROOF", 5, 5); p.glass(1624, 82, 1676, 150, 5, 5); p.line(222, 284, 1770, 284, 6)
    for a, b in ((560, 800), (900, 1140), (1290, 1550)): p.path(f"M{a},10 L{a+12},-4 H{b} L{b+12},10Z", "STEEL", 6)
    p.bellows(1770, 40, 40, 286)
    if T.FOLLOW:                                                                                        # Mark 3 coach
        x = 1810; p.bogie(x+200, x+460); p.path(f"M{x+20},278 H{x+1500} V302 H{x+20}Z", "INK"); b = f"M{x},30 Q{x},10 {x+20},10 H{x+1500} V292 H{x}Z"
        p.path(b, "ROOF", 10); p.clip(b); p.rect(x-5, 0, x+1500, 44, "BAND"); p.rect(x-5, 248, x+1500, 300, "MIDNIGHT"); p.unclip(); p.path(b, w=9)
        p.rect(x+44, 64, x+144, 276, "MIDNIGHT", 5, 6); p.glass(x+70, 88, x+118, 180, 6, 5); p.rect(x+190, 90, x+1500, 192, "BAND", 6)
        for i in range(6): p.glass(x+204+i*204, 100, x+388+i*204, 182, 10)
    return "".join(p.o)

# ---- Class 318, 320 and 769: cars of 20 m, like the Class 150 -----------------------------------------------------------
E3 = 1978
W3 = ((310, 420), (430, 540), (736, 850), (866, 980), (996, 1110), (1126, 1240), (1448, 1560), (1576, 1688), (1704, 1816), (1832, 1920))
B3 = (360, 250, 1670)
D318 = f"M{E3},10 H100 Q70,12 64,42 L56,122 V322 Q56,332 66,332 H152 L168,292 H{E3}Z"
def class318():
    def front(p): p.path("M20,44 H96 V140 H20Z", "INK"); p.path("M20,140 H88 V256 H20Z", "YELLOW"); p.rect(20, 256, 176, 350, "BAND")
    def after(p): p.path("M66,54 H82 V128 H60Z", "GLASS"); p.path("M70,58 h7 l-5,66 h-7Z", "SHINE"); p.line(96, 48, 96, 140, 4); p.line(56, 140, 96, 140, 4); p.line(88, 140, 88, 256, 4); p.rect(116, 84, 170, 176, "GLASS", 5, 6); p.path("M124,88 h12 l-8,84 h-8Z", "SHINE"); p.circ(74, 228, 9, "WHITE", 5)
    return emu(D318, E3, "NAVY", [(562, "BLUE"), (1264, "BLUE")], W3, front, B3, "ROOF", lambda p: _sky(p, 740, 1230), cab=(192, 262, "NAVY"), dots=(184, 4), slot=118, after=after, radius=8, door_y=(62, 274))

D320 = f"M{E3},10 H150 C120,11 104,22 98,46 L70,160 Q56,178 56,206 V316 Q56,334 70,334 H160 L178,292 H{E3}Z"
def class320():
    def front(p): p.path("M20,30 H120 L88,164 H20Z", "INK"); p.path("M20,168 H92 L98,232 H20Z", "YELLOW")
    def after(p):
        p.path("M102,48 H116 L88,158 H74Z", "GLASS"); p.path("M106,54 h7 l-24,98 h-7Z", "SHINE"); p.line(88, 166, 60, 166, 4); p.path("M92,166 L98,232 H58", w=4)
        p.path("M58,216 H88 V230 H58Z", "WHITE", 4); p.path("M144,88 H180 V174 H124Z", "GLASS", 6); p.path("M152,92 h12 l-18,78 h-12Z", "SHINE")
    return emu(D320, E3, "NAVY", [(562, "BLUE"), (1264, "BLUE")], W3, front, B3, "ROOF", lambda p: _sky(p, 740, 1230), cab=(200, 268, "NAVY"), dots=(190, 4), slot=118, after=after, radius=8, door_y=(62, 274))

D769 = f"M{E3},10 H126 C92,12 82,26 78,54 L58,186 V318 Q58,332 70,332 H156 L172,292 H{E3}Z"
def class769():
    def front(p): p.path("M20,40 H84 V262 H20Z", "YELLOW"); p.rect(20, 262, 180, 350, "BAND")
    def after(p):
        p.path("M80,60 H88 V150 H68Z", "GLASS", 5); p.line(84, 150, 84, 262, 4); p.circ(76, 214, 8, "WHITE", 4)
        p.rect(116, 84, 170, 176, "GLASS", 5, 6); p.path("M124,88 h12 l-8,84 h-8Z", "SHINE")
    return emu(D769, E3, "WHITE", [(562, "MIDNIGHT"), (1264, "MIDNIGHT")], W3, front, B3, "BAND",
               lambda p: (_north(p, 700, dots=440), p.rect(546, 44, 728, 290, "WHITE")), cab=(192, 262, "MIDNIGHT"), slot=118, after=after, radius=8, line="ORANGE", diesel=True, door_y=(62, 274))

# ---- Class 323 ---------------------------------------------------------------------------------------------------------------
E323 = 2281
D323 = f"M{E323},10 H200 C160,11 138,24 126,54 L82,186 Q62,210 60,246 V318 Q60,336 76,338 H170 L196,292 H{E323}Z"
def class323():
    def front(p):
        p.path("M20,-5 H176 L160,60 L128,300 H20Z", "YELLOW"); p.path("M20,300 H210 V350 H20Z", "BAND")
    def after(p):
        p.path("M126,62 H140 L108,178 H88Z", "INK", 5); p.path("M128,68 h7 l-28,104 h-9Z", "SHINE"); p.path("M176,46 L160,60 L128,300", w=4)
        p.path("M66,222 H104 V244 H62Z", "INK", 3); p.circ(78, 233, 7, "WHITE"); p.path("M190,88 H226 V176 H172Z", "GLASS", 6); p.path("M198,92 h12 l-16,80 h-12Z", "SHINE")
    return emu(D323, E323, "WHITE", [(640, "WHITE"), (1500, "MIDNIGHT")],
               ((340, 450), (464, 610), (826, 966), (986, 1126), (1146, 1286), (1306, 1446), (1686, 1826), (1846, 1986), (2006, 2146)), front, (450, 260, 1830), "STEEL",
               lambda p: _north(p, 960, dots=850), cab=(244, 314, "MIDNIGHT"), after=after, line="ORANGE", slot=122)

# ---- Class 333 ---------------------------------------------------------------------------------------------------------------
E333 = 2374
D333 = f"M{E333},10 H290 C220,11 176,30 146,70 L84,196 Q62,214 58,250 V318 Q58,338 74,340 H214 L236,292 H{E333}Z"
def class333():
    def front(p):
        p.path("M20,-5 H330 C280,40 262,90 258,200 H20Z", "INK"); p.path("M20,204 H250 L232,350 H20Z", "YELLOW"); p.path("M20,284 H120 V324 H20Z", "INK")
    def after(p):
        p.path("M196,46 C176,60 166,74 158,90 L112,186 H92 L150,76 C160,60 172,50 186,42Z", "SHINE"); p.path("M82,204 H250", w=4)
        p.path("M92,218 Q132,212 142,226 Q132,240 84,238Z", "INK", 3); p.circ(104, 228, 7, "WHITE")
    return emu(D333, E333, "WHITE", [(740, "WHITE"), (1560, "MIDNIGHT")],
               ((400, 550), (566, 716), (920, 1070), (1086, 1236), (1252, 1396), (1412, 1540), (1750, 1900), (1916, 2066), (2082, 2232)), front, (450, 260, 1920), "BAND",
               lambda p: _north(p, 1010, dots=620), band=(380, 2320), cab=(286, 352, "MIDNIGHT"), after=after, line="ORANGE", radius=6)

# ---- Class 334 ---------------------------------------------------------------------------------------------------------------
E334 = 2101
D334 = f"M{E334},10 H300 C220,12 170,36 138,86 L88,176 C66,206 58,230 58,262 V320 Q58,342 78,344 H200 L226,292 H{E334}Z"
def class334():
    def front(p): p.path("M20,150 H104 L124,176 L112,236 H20Z", "YELLOW"); p.path("M20,262 H214 V350 H20Z", "BAND")
    def after(p):
        p.path("M206,40 C182,54 166,72 154,94 L118,156 H148 L212,72 Q222,50 206,40Z", "GLASS", 7); p.path("M196,56 l12,2 l-62,92 h-18Z", "SHINE")
        p.path("M112,152 L124,176 L112,236 H62", w=4); p.path("M126,184 L150,170 V232 L120,246Z", "INK", 3); p.circ(137, 192, 8, "WHITE"); p.circ(134, 218, 8, "WHITE")
        p.path("M230,92 H262 V176 H190Z", "GLASS", 6)
    return emu(D334, E334, "NAVY", [(660, "PALE"), (1340, "PALE")],
               ((394, 490), (520, 634), (850, 996), (1016, 1150), (1170, 1310), (1528, 1672), (1692, 1836), (1856, 2000)), front, (420, 250, 1740), "BAND",
               lambda p: _saltire(p, 214, 850, 1310), cab=(300, 372, "NAVY"), after=after, slot=122)

# ---- Class 380 and 385: a door in the front ------------------------------------------------------------------------------------
E380 = 2378
D380 = f"M{E380},10 H200 C150,12 126,28 118,60 L84,220 Q66,240 62,270 V322 Q62,340 78,342 H186 L212,292 H{E380}Z"
def _nose(p, x0=42, x1=108, y1=256):
    p.rect(x0, 30, x1, y1, "BAND", 8, 8); p.rect(x0+1, 44, x0+15, y1-12, "YELLOW", 3)
    for x in (x0+30, x0+44): p.line(x, 40, x, y1-8, 4)
def class380():
    def front(p): p.path("M20,-5 H190 L160,176 H20Z", "INK"); p.path("M20,212 H128 L170,196 L160,232 L120,250 H20Z", "YELLOW")
    def after(p):
        p.path("M144,60 H168 L146,170 H122Z", "GLASS", 5); p.path("M150,66 h10 l-20,98 h-10Z", "SHINE"); _lamp(p, "M108,222 L152,208 L146,226 L112,240 H104Z", 126, 226)
        p.path("M206,90 H232 V176 H190Z", "GLASS", 6)
    return emu(D380, E380, "NAVY", [(690, "PALE"), (1590, "PALE")],
               ((362, 500), (520, 658), (886, 1026), (1046, 1186), (1206, 1346), (1366, 1556), (1784, 1924), (1944, 2084), (2104, 2240)), front, (430, 260, 1950), "BAND",
               lambda p: _saltire(p, 178, 890, 1560), band=(346, 2300), cab=(256, 328, "NAVY"), before=_nose, after=after, line="BLUE")

E385 = 2364
D385 = f"M{E385},10 H230 C180,12 152,26 142,58 L116,206 C84,226 52,250 46,282 C44,312 52,338 80,342 H212 L236,292 H{E385}Z"
def class385():
    def front(p): p.path("M20,-5 H250 C214,18 200,34 194,60 L180,150 H20Z", "INK"); p.path("M20,160 H160 L128,232 H20Z", "YELLOW")
    def after(p):
        p.path("M160,62 H186 L172,150 H146Z", "GLASS", 5); p.path("M166,68 h10 l-14,76 h-10Z", "SHINE")
        p.path("M190,112 Q210,112 206,136 L190,196 Q182,206 166,204 L160,194Z", "INK", 3); p.circ(192, 138, 8, "WHITE"); p.circ(184, 166, 8, "WHITE"); p.circ(174, 190, 6, "WHITE")
        p.path("M58,276 Q110,258 170,262", w=4)
    return emu(D385, E385, "NAVY", [(712, "PALE"), (1530, "PALE")],
               ((420, 552), (902, 1036), (1056, 1190), (1210, 1344), (1364, 1498), (1722, 1862), (1882, 2022), (2042, 2182)), front, (470, 260, 1930), "BAND",
               lambda p: _saltire(p, 214, 480, 1500), cab=(316, 386, "NAVY"), before=lambda p: _nose(p, 52, 130, 240), after=after, line="ORANGE", radius=14)

# ---- Class 777: two cars stand on one bogie ---------------------------------------------------------------------------------------
E777 = 1740
D777 = f"M{E777},12 H190 C146,13 122,28 114,62 L84,240 L74,262 V316 Q74,334 88,336 H206 L232,298 H{E777}Z"
def class777():
    p = Pen(); p.rail(); p.path("M216,280 H1900 V306 H216Z", "INK"); p.box(620, 830, 350, "panels"); p.box(850, 1080, 346, "vent"); p.box(1100, 1420, 350, "panels")
    p.bogie(320, 560, 38); p.bogie(1643, 1883, 38); p.coupler(); p.path(D777, "YELLOW", 12); p.clip(D777)
    p.rect(150, -5, 1760, 38, "BAND")
    p.path("M430,78 H1760 V262 H480 Q440,262 440,220Z", "STEEL"); p.path("M20,-5 H160 L142,60 L118,250 H20Z", "INK"); p.path("M20,264 H112 V350 H20Z", "BAND"); p.unclip()
    p.path("M126,60 H140 L116,190 H102Z", "GLASS"); p.path("M130,66 h6 l-20,118 h-7Z", "SHINE"); p.path("M146,42 L142,60 L118,250", w=4)
    p.path("M92,206 L112,200 L106,240 L86,240Z", "WHITE", 4); p.line(100, 208, 96, 236, 3); p.path(D777, w=9); p.line(170, 38, E777, 38, 4)
    p.path("M196,66 H330 V270 H250 Q232,268 226,240 L180,120 Q174,66 196,66Z", "INK", 4); p.glass(206, 84, 318, 176, 10); p.rect(312, 200, 318, 222, "WHITE", 2)
    p.rect(1010, 56, 1190, 276, "YELLOW")
    for a, b in ((470, 640), (656, 826), (842, 990), (1212, 1370), (1386, 1544), (1560, 1700)): p.glass(a, 94, b, 192, 14, 6, slot=120)
    p.doors(1025, 150, "YELLOW", 60, 278, None, (84, 196), 42, 16); p.button(1186, 130); p.rect(900, 52, 913, 68, "ORANGE", 2, 3); p.line(232, 289, E777, 289, 6)
    for x in (420, 820, 1280): _pod(p, x, 260, y=10)
    p.bellows(E777, 46, 34, 290)
    if T.FOLLOW:
        x = E777+46; p.path(f"M{x},12 H{x+1300} V298 H{x}Z", "YELLOW", 9); p.rect(x+5, 17, x+1300, 38, "BAND"); p.rect(x+40, 78, x+1300, 262, "STEEL")
        for i in range(2): p.glass(x+60+i*176, 94, x+222+i*176, 192, 14, 6, slot=120)
        p.rect(x+426, 56, x+606, 276, "YELLOW"); p.doors(x+441, 150, "YELLOW", 60, 278, None, (84, 196), 42, 16)
        for i in range(3): p.glass(x+630+i*176, 94, x+792+i*176, 192, 14, 6, slot=120)
    return "".join(p.o)

# ---- Class 331: the Class 195 with electric power -----------------------------------------------------------------------------------
def class331():
    s = T.class195(); old, new = Pen(), Pen()
    old.box(660, 800, 346, "vent"); old.box(816, 1100, 352, "panels"); old.box(1116, 1240, 354, "fan"); old.box(1256, 1420, 352, "louvre"); old.box(1436, 1700, 344, "panels")
    new.box(680, 960, 346, "panels"); new.box(980, 1260, 350, "panels"); new.box(1280, 1420, 344, "vent"); new.box(1440, 1700, 346, "panels")
    old, new = "".join(old.o), "".join(new.o); assert s.count(old) == 1; s = s.replace(old, new)
    if T.FOLLOW:
        p = Pen(); p.rect(2451, 15, 3000, 40, "STEEL"); _panto(p, 2590)
        for a in (2560, 2730, 2900): p.glass(a, 100, a+140, 188, 18, 6)
        s += "".join(p.o)
    return s

# ---- Versions of shapes that exist -----------------------------------------------------------------------------------------------------
def class150_northern():
    def paint(p): _north(p, 730, dots=430); p.rect(544, 40, 726, 290, "WHITE")                     # the door is dark blue on a white panel
    return class150("WHITE", "MIDNIGHT", "MIDNIGHT", line="ORANGE", detail="WHITE", paint=paint)

def class155():
    end = 2320; p = Pen(); p.rail(); p.path(f"M160,270 H{end} V298 H160Z", "INK"); B = f"M{end},292 V8 H96 Q66,10 60,40 L52,120 V326 Q52,334 60,334 H150 L166,292Z"
    p.box(660, 780, 346, "vent"); p.box(796, 1040, 356, "louvre"); p.box(1056, 1170, 356, "fan"); p.tank(1190, 1250); p.box(1266, 1480, 350, "panels"); p.box(1496, 1640, 344, "louvre")
    p.bogie(290, 550); p.bogie(1890, 2150); p.coupler(); p.rect(26, 52, 62, 268, "STEEL", 4, 8); p.line(38, 56, 38, 264, 4); p.line(49, 56, 49, 264, 4)
    p.path(B, "WHITE", 12); p.clip(B); _north(p, 860, dots=600); p.rect(20, -5, end+10, 44, "BAND"); p.rect(92, 44, end+10, 51, "ORANGE")
    p.path("M20,44 H92 V130 L84,196 H20Z", "INK"); p.path("M20,196 H84 L92,270 V350 H20Z", "YELLOW"); p.rect(20, 296, 180, 350, "BAND")
    p.path("M92,44 V130 L84,196 L92,270 V296", w=4); p.unclip(); p.circ(74, 236, 9, "WHITE", 5); p.path(B, w=9); p.line(58, 44, end, 44, 4)
    p.rect(114, 84, 168, 176, "GLASS", 5, 6); p.line(141, 86, 141, 174, 4); p.path("M120,90 h12 l-6,80 h-6Z", "SHINE")
    for x, ink in ((206, "WHITE"), (2130, "MIDNIGHT")): p.rect(x, 62, x+104, 276, ink, 4, 6); p.glass(x+24, 84, x+80, 178, 6, 6)
    p.button(324, 128); p.button(2102, 128); p.rect(372, 90, 2010, 186, "BAND", 8)
    for i in range(9):
        a = 388+i*180
        if i == 1: p.display(a, 100, a+160, 176)
        else: p.glass(a, 100, a+160, 176, 8, slot=118)
    p.line(166, 280, end, 280, 6); p.rect(1180, 58, 1193, 74, "ORANGE", 2, 3)
    for x in (420, 900, 1380, 1860): p.rect(x, 12, x+130, 30, "BAND", 5, 4)
    p.bellows(end, 46, 34, 276)
    if T.FOLLOW:
        x = end+46; p.path(f"M{x},10 H{x+900} V292 H{x}Z", "WHITE", 9); p.rect(x+5, 15, x+900, 44, "BAND"); p.rect(x+5, 44, x+900, 51, "ORANGE")
        p.rect(x+70, 62, x+174, 276, "MIDNIGHT", 4, 6); p.glass(x+94, 84, x+150, 178, 6, 6); p.rect(x+240, 90, x+900, 186, "BAND", 8)
        for i in range(3): p.glass(x+256+i*180, 100, x+416+i*180, 176, 8, slot=118)
    return "".join(p.o)

def class158_northern():
    return sprinter158("WHITE", None, ("WHITE", "MIDNIGHT"), line="ORANGE", roof="BAND", paint=lambda p: _north(p, 800, dots=630))
def class158_scotrail():
    return sprinter158("NAVY", None, "PALE", roof="BAND", detail="NAVY", paint=lambda p: _saltire(p, 150, 620, 1900, 6))
def class170_northern():
    return turbo.turbostar("WHITE", "MIDNIGHT", "PALE", roof="BAND", front="YELLOW", line="ORANGE", paint=lambda p: (_north(p, 900, dots=350), p.path("M1690,-5 H1950 V300 H1690Z", "MIDNIGHT")), detail="WHITE")
def class170_scotrail():
    p = Pen(); _saltire(p, 200, n=4, y0=78, y1=262); p.glass(217, 92, 263, 192, 2, 6, split=142)              # the dots are also on the door of the driver
    return turbo.turbostar("NAVY", "NAVY", "PALE", roof="BAND", front="YELLOW", detail="NAVY", cab_side="INK", paint=lambda q: _sky(q, 860, 1750))+"".join(p.o)
def class153_scotrail():
    """Highland Explorer: blue with the white dots at the cab, then a painted view of hills, a cow, a bicycle and a bridge."""
    def paint(p):
        p.rect(540, 40, 2400, 300, "PASTEL"); p.path("M470,-5 H640 L540,300 H470Z", "NAVY")
        p.path("M560,250 L700,190 L820,214 L960,180 L1120,216 L1300,186 L1460,214 L1640,184 L1800,214 L1960,190 L2400,230 V300 H540Z", "LEAF")
        p.path("M540,300 L700,240 L900,262 L1100,244 L1500,264 L1900,240 L2400,262 V300Z", "GREEN")
        p.rect(1140, 206, 1560, 218, "WHITE")                                                            # a bridge
        for i in range(8): p.path(f"M{1144+i*52},218 h12 v34 h-12Z", "WHITE")
        _saltire(p, 326, n=5)
    s = class153("NAVY", None, "PALE", detail="WHITE", roof="BAND", line="ORANGE", paint=paint); p = Pen()
    for x in (780, 870): p.circ(x, 246, 22, "none", 5)                                                    # a bicycle
    p.path("M780,246 L804,214 H852 L870,246 M804,214 L822,246 L852,214 M822,246 H780 M796,208 H812 M852,214 L848,202 H862", w=5)
    p.path("M610,232 Q612,214 634,214 H694 Q712,214 714,236 V254 H700 V268 H688 V254 H640 V268 H628 V254 H616Z", "UMBER", 4)                # a Highland cow
    p.path("M590,222 Q594,206 612,206 Q630,206 632,222 V240 Q626,250 612,250 Q598,250 592,240Z", "UMBER", 4); p.path("M596,212 Q576,212 572,196 M628,212 Q648,212 652,196", w=5); p.circ(604, 238, 3, "WHITE"); p.circ(619, 238, 3, "WHITE")
    return s+"".join(p.o)

def class156_scotrail():
    """The Class 156 of trains.py in blue: change the inks and take away the sweep and the dots of Northern."""
    s = T.class156(); q = Pen()
    q.rect(420, 252, 2300, 280, "PALE"); q.path("M20,-5 H640 C630,110 560,220 420,300 H20Z", "MIDNIGHT"); n = Pen(); _saltire(n, 104, 700, 1900, 4)
    for x, f in ((1000, "SKY"), (1034, "ROSE"), (1068, "YELLOW"), (1102, "SKY")): q.circ(x, 220, 10, f)
    for i, o in enumerate(q.o): assert s.count(o) == 1; s = s.replace(o, "".join(n.o) if i == 0 else "")
    a, b = Pen(), Pen()
    a.path(T.CAB156, "WHITE", 12); b.path(T.CAB156, "NAVY", 12)
    a.rect(196, 62, 306, 276, "WHITE", 4, 6); b.rect(196, 62, 306, 276, "PALE", 4, 6)
    a.rect(2010, 62, 2120, 276, "MIDNIGHT", 4, 6); b.rect(2010, 62, 2120, 276, "PALE", 4, 6)
    a.line(640, 58, 2270, 58, 5, "ORANGE"); b.line(640, 58, 2270, 58, 5, "BLUE")
    a.rect(20, -5, 2300, 44, "ROOF"); b.rect(20, -5, 2300, 44, "BAND")
    if T.FOLLOW: a.path("M2328,276 V36 Q2330,12 2356,8 H3000 V276Z", "WHITE", 9); b.path("M2328,276 V36 Q2330,12 2356,8 H3000 V276Z", "NAVY", 9)
    for x in (420, 900, 1380, 1860): a.rect(x, 12, x+130, 30, "ROOF", 5, 4); b.rect(x, 12, x+130, 30, "BAND", 5, 4)
    for o, w in zip(a.o, b.o): assert s.count(o) == 1, o; s = s.replace(o, w)
    return s

# ---- small toy trains, 108 x 44 ---------------------------------------------------------------------------------------------------------------
SHAPE = {"flat": f"M87,{Y0} H30 Q23,{Y0} 23,9 V{Y1} H87Z", "round": f"M87,{Y0} H38 Q30,{Y0} 28,8 L23,24 V{Y1} H87Z",
         "slope": f"M87,{Y0} H46 Q37,{Y0} 32,9 L23,24 V{Y1} H87Z"}
SCREEN = {"flat": "M20,7 H28 V21 H20Z", "round": "M20,0 H36 L28,20 H20Z", "slope": "M20,0 H44 L30,20 H20Z"}
def _toy(p, shape, body, front="YELLOW", gangway=False, scot=False, door="MIDNIGHT", cab="MIDNIGHT", x=74, single=False, low=None):
    if gangway: p.rect(19, 8, 27, 30, "INK", 1)
    d = SHAPE[shape]; p.clip(d); p.rect(20, Y0, 107, Y1, body)
    if not scot: p.path(f"M20,{Y0} H{x+4} L{x-6},{Y1} H20Z", cab)
    if low: p.path(low[0], low[1])
    p.rect(30, Y0, 107, 6, "BAND"); p.path(SCREEN[shape], "INK"); p.path(f"M20,20 H29 L28,{Y1} H20Z", front)
    if scot:
        for y, a in ((9, 42), (14, 38), (19, 35), (24, 38), (29, 42)): p.circ(a, y, 1.9, "WHITE"); p.circ(a+5, y, 1.5, "WHITE")
    else: p.rect(38 if shape == "slope" else 33, WT, 43, WB, "WHITE", 1)
    if single: p.rect(51, 7, 61, 32, door, 0, 2); p.rect(54, WT, 58, WB, "INK")
    else: _door(p, 49, door, 7)
    if scot: p.rect(70, WT, 83, WB, "WHITE", 1)
    else: _window(p, 73, 84)
    p.unclip(); p.path(d, w=2)
def _nt(shape, **k): return lambda p: _toy(p, shape, "WHITE", door="WHITE", **k)
def _sr(shape, door="WHITE", **k): return lambda p: _toy(p, shape, "NAVY", scot=True, door=door, **k)

def toy_43(p):
    d = f"M87,{Y0} H52 L30,18 Q20,22 20,28 L23,{Y1} H87Z"
    p.clip(d); p.rect(10, 0, 107, Y1, "MIDNIGHT"); p.path("M62,0 H107 V26 H88 L82,20 H76 L72,14 H66Z", "WHITE"); p.rect(50, Y0, 107, 6, "BAND"); p.path("M10,0 H56 L42,24 H10Z", "YELLOW")
    p.path("M48,5 H52 L43,17 H33Z", "INK"); p.unclip(); p.path(d, w=2); p.rect(55, 9, 61, 31, "MIDNIGHT", 1, 2); p.rect(56.5, WT, 59.5, 18, "WHITE")
    for x in (70, 75, 80): p.line(x, 10, x, 20, 2)
def toy_777(p):
    d = SHAPE["round"]; p.clip(d); p.rect(20, 0, 107, Y1, "YELLOW"); p.rect(66, 8, 107, 28, "BAND"); p.rect(32, 0, 107, 6, "BAND"); p.path(f"M20,0 H36 L30,20 L28,{Y1} H20Z", "INK")
    p.path("M36,9 H45 V29 H41Z", "INK"); _door(p, 49, "YELLOW", 7); p.rect(70, WT, 83, WB, "WHITE", 1); p.unclip(); p.path(d, w=2)

M20, M23 = ((1.45, 62), (1.0, 88)), ((1.45, 62), (1.10, 88))
def cut(end): return (0, end+48)
TRAINS = {   # folder: (function, title, background, title ink, portrait (scale, x), landscape (scale, x), cut-out x0, x1)
    "class43-scotrail":   (class43, "Aviemore", "PASTEL", "INK", (1.42, 62), (1.10, 88), 0, 1812),
    "class150-northern":  (class150_northern, "Buxton", "CREAM", "INK", (1.45, 62), (1.30, 88), *CUT150),
    "class155-northern":  (class155, "Bridlington", "YELLOW", "INK", *M23, *cut(2320)),
    "class158-northern":  (class158_northern, "Settle", "PASTEL", "INK", (1.45, 62), (1.16, 88), *CUT158),
    "class170-northern":  (class170_northern, "Harrogate", "IVORY", "MIDNIGHT", (1.45, 62), (1.08, 90), *turbo.CUT),
    "class323-northern":  (class323, "Glossop", "LEAF", "INK", *M23, *cut(E323)),
    "class331-northern":  (class331, "Blackpool", "SKY", "WHITE", (1.45, 62), (.72, 88), 0, 2448),
    "class333-northern":  (class333, "Ilkley", "ROSE", "WHITE", *M23, *cut(E333)),
    "class769-northern":  (class769, "Southport", "CREAM", "INK", (1.45, 62), (.84, 88), *cut(E3)),
    "class777-merseyrail": (class777, "New Brighton", "BLUE", "WHITE", (1.45, 62), (1.10, 88), *cut(E777)),
    "class153-scotrail":  (class153_scotrail, "Oban", "IVORY", "NAVY", (1.45, 62), (.75, 74), *CUT153),
    "class156-scotrail":  (class156_scotrail, "Mallaig", "YELLOW", "NAVY", (1.45, 62), (1.16, 88), 0, 2330),
    "class158-scotrail":  (class158_scotrail, "Kyle", "WHITE", "NAVY", (1.45, 62), (1.16, 88), *CUT158),
    "class170-scotrail":  (class170_scotrail, "Elgin", "CREAM", "NAVY", (1.45, 62), (1.08, 90), *turbo.CUT),
    "class318-scotrail":  (class318, "Lanark", "IVORY", "NAVY", (1.45, 62), (.84, 88), *cut(E3)),
    "class320-scotrail":  (class320, "Balloch", "ROOF", "NAVY", (1.45, 62), (.84, 88), *cut(E3)),
    "class334-scotrail":  (class334, "Helensburgh", "YELLOW", "NAVY", (1.45, 62), (.80, 88), *cut(E334)),
    "class380-scotrail":  (class380, "Largs", "CREAM", "NAVY", (1.45, 62), (.72, 88), *cut(E380)),
    "class385-scotrail":  (class385, "Edinburgh", "WHITE", "NAVY", (1.45, 62), (.72, 88), *cut(E385)),
}
END = (22, 87)
TOYS = {
    "class43-scotrail":   (toy_43, 20, 87),
    "class150-northern":  (_nt("flat", gangway=True), *END),
    "class155-northern":  (_nt("flat", gangway=True, single=True), *END),
    "class158-northern":  (_nt("round", gangway=True), *END),
    "class170-northern":  (_nt("slope"), *END),
    "class323-northern":  (_nt("round", x=68), *END),
    "class331-northern":  (civity, *END),
    "class333-northern":  (_nt("slope", x=70), *END),
    "class769-northern":  (_nt("flat"), *END),
    "class777-merseyrail": (toy_777, *END),
    "class153-scotrail":  (_sr("flat", gangway=True, single=True, low=("M62,26 L72,20 L82,25 L96,18 V34 H62Z", "GREEN")), *END),
    "class156-scotrail":  (_sr("flat", gangway=True, single=True), *END),
    "class158-scotrail":  (_sr("round", gangway=True), *END),
    "class170-scotrail":  (_sr("slope"), *END),
    "class318-scotrail":  (_sr("flat", door="BLUE"), *END),
    "class320-scotrail":  (_sr("round", door="BLUE"), *END),
    "class334-scotrail":  (_sr("slope"), *END),
    "class380-scotrail":  (_sr("round", gangway=True), *END),
    "class385-scotrail":  (_sr("slope", gangway=True), *END),
}
