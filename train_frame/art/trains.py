"""The trains. Each function returns SVG shapes for one train that faces left."""
import importlib.util, pathlib
from trainart import Pen

FOLLOW = True            # False: leave out the next vehicle (for cut-outs)

STAR = ("M2046,10 L172,10 C140,13 106,20 88,31 Q75,40 75,60 L62,200 Q59,232 60,250 L61,304 L82,344 "
        "H159 L189,290 H264 L279,271 H2046Z")                          # Electrostar gangway-type cab

def star_under(p, w1=(233, 492), w2=(1643, 1901)):
    p.path("M250,268 H2046 V292 H250Z", "INK")
    p.tank(556, 604); p.box(620, 690, 354, "vent"); p.box(690, 774, 354, "louvre")
    p.box(790, 1056, 354, "panels"); p.box(1076, 1183, 354, "fan"); p.box(1195, 1290, 340, "louvre")
    p.box(1290, 1387, 340); p.box(1398, 1424, 356); p.box(1440, 1526, 354, "louvre")
    p.bogie(*w1); p.bogie(*w2)

def cab_window(p):
    p.path("M138,95 H168 V151 H137 Q131,151 132,145 L135,99 Q135,95 138,95Z", "INK", 3)
    p.path("M142,112 H164 V146 H139Z", "GLASS")

def star_end(p, f="WHITE", y1=271):
    p.line(1969, 12, 1969, 270, 6); p.bellows(2046)
    if FOLLOW: p.path(f"M2106,10 H2600 V{y1} H2106Z", f, 9)

def class378():
    p = Pen(); p.rail(); star_under(p); p.coupler()
    p.path(STAR, "WHITE", 12); p.clip(STAR)
    p.rect(168, 0, 2060, 68, "ROOF"); p.rect(168, 68, 2060, 73, "ORANGE"); p.rect(248, 104, 2060, 194, "BAND")
    p.rect(168, 239, 2060, 247, "ORANGE"); p.rect(168, 247, 2060, 272, "BLUE")
    p.rect(40, 0, 168, 350, "YELLOW"); p.path("M40,0 H168 V68 H40Z", "CREAM")
    p.path("M40,254 Q100,240 168,239 V247 Q100,248 40,263Z", "ORANGE")
    p.path("M40,263 Q100,248 168,247 V262 H300 V350 H40Z", "BLUE"); p.path("M40,304 H300 V350 H40Z", "NAVY")
    p.path("M40,68 L85,68 Q74,150 64,222 L40,222Z", "INK"); p.unclip()
    p.path(STAR, w=9)
    p.line(168, 12, 168, 288, 6); p.line(62, 273, 168, 273, 3.5); p.line(250, 271.5, 2046, 271.5, 6)
    p.circ(134, 300, 6.5, "SHINE", 4); p.circ(119, 222, 9.5, "YELLOW", 3)
    p.rect(140, 219, 157, 236, "YELLOW", 2, 3); p.line(143, 227.5, 154, 227.5, 3)
    cab_window(p)
    p.rect(170, 74, 249, 270, "WHITE"); p.rect(170, 239, 249, 247, "ORANGE"); p.rect(170, 247, 249, 270, "BLUE")
    p.path("M171,74 H249 V270 H171", w=4.5)
    p.glass(184, 94, 232, 198, 2, 6, split=146); p.rect(205, 209, 211, 222, "INK", 2)
    for a, b in ((452, 506), (728, 782), (1339, 1394), (1629, 1684), (1705, 1760)): p.glass(a, 112, b, 187)
    for a, b in ((290, 442), (805, 957), (1165, 1316), (1785, 1938)): p.glass(a, 112, b, 187, slot=128)
    p.display(983, 112, 1139, 187)
    for x in (359, 844, 1245, 1741): p.grille(x)
    p.rect(1053, 78, 1066, 94, "ORANGE", 2, 3)
    for x in (535, 1431): p.doors(x); p.button(x+161)
    p.roofhatch(); p.roofbox(492); p.roofbox(1389)
    star_end(p); return "".join(p.o)

def _star_gangway(p):
    """Rubber gangway on the cab front (375 and 377)."""
    p.rect(36, 48, 84, 262, "STEEL", 4, 8)
    for x in (48, 59): p.line(x, 52, x, 258, 4)

def _star_mainline_windows(p):
    p.glass(277, 110, 332, 184); p.glass(1602, 110, 1755, 184, slot=126); p.glass(1782, 110, 1918, 184)
    p.display(358, 110, 505, 184, 20); p.glass(711, 110, 857, 184, slot=126)
    for a, b in ((888, 1035), (1065, 1211)): p.glass(a, 110, b, 184)
    p.display(1239, 110, 1388, 184, 20)

def class377():
    p = Pen(); p.rail(); star_under(p); _star_gangway(p); p.coupler()
    p.path(STAR, "WHITE", 12); p.clip(STAR)
    p.rect(168, 0, 2060, 68, "ROOF"); p.rect(168, 236, 2060, 272, "PALE")
    p.path("M30,-5 H168 V68 H740 C790,80 838,150 832,190 C826,232 800,262 760,275 H300 V350 H30Z", "LEAF")
    p.path("M2060,68 H1960 C1900,86 1872,140 1872,180 C1872,230 1900,262 1950,275 H2060Z", "LEAF")
    p.rect(168, 68, 2060, 73, "ORANGE"); p.rect(250, 74, 535, 85, "YELLOW")
    p.path("M250,103 H150 Q108,108 104,145 Q108,184 150,188 H250Z", "FOREST")
    p.rect(1925, 103, 2060, 191, "FOREST")
    p.path("M40,68 L85,68 Q74,150 64,205 L40,205Z", "INK"); p.path("M40,205 H74 L70,252 H40Z", "YELLOW"); p.unclip()
    p.path(STAR, w=9)
    for a, b in ((262, 520), (702, 1402), (1586, 1925)): p.rect(a, 103, b, 191, "BAND", 0, 0)
    _star_mainline_windows(p)
    p.line(168, 12, 168, 288, 6); p.line(62, 273, 168, 273, 3.5); p.line(250, 271.5, 2046, 271.5, 6)
    p.circ(134, 300, 6.5, "SHINE", 4); p.circ(119, 222, 9.5, "LEAF", 3); cab_window(p)
    p.rect(168, 74, 249, 270, "LEAF"); p.rect(166, 103, 249, 188, "FOREST"); p.path("M171,74 H249 V270 H171", w=4.5)
    p.glass(184, 94, 232, 188, 2, 6, split=141); p.rect(205, 205, 211, 220, "INK", 2)
    for x in (1000, 1300, 1700): p.grille(x)
    p.rect(1053, 78, 1066, 94, "ORANGE", 2, 3)
    for x in (535, 1431): p.doors(x, f="FOREST", y0=74, top=None, g=(106, 190), gw=33, inset=17, inner="YELLOW"); p.circ(x+62, 150, 4.5, "INK"); p.circ(x+92, 150, 4.5, "INK")
    p.roofhatch(); p.roofbox(492); p.roofbox(1389)
    star_end(p, "LEAF"); return "".join(p.o)

def class375():
    p = Pen(); p.rail(); star_under(p); _star_gangway(p); p.coupler()
    p.path(STAR, "MIDNIGHT", 12); p.clip(STAR)
    p.rect(168, 68, 2060, 74, "ORANGE"); p.path("M30,68 H168 V74 H30Z", "ORANGE")
    p.path("M40,74 L92,74 Q82,150 74,195 L40,195Z", "INK"); p.path("M40,195 H76 L70,252 H40Z", "YELLOW"); p.unclip()
    p.path(STAR, w=9)
    for a, b in ((262, 520), (702, 1402), (1586, 1925)): p.rect(a, 103, b, 191, "BAND", 0, 0)
    _star_mainline_windows(p)
    p.line(168, 12, 168, 288, 6); p.line(62, 273, 168, 273, 3.5); p.line(250, 271.5, 2046, 271.5, 6)
    p.circ(134, 300, 6.5, "SHINE", 4); p.circ(119, 222, 9.5, "MIDNIGHT", 3); cab_window(p)
    p.path("M171,77 H249 V270 H171", w=4.5); p.glass(184, 94, 232, 188, 2, 6, split=141); p.rect(205, 205, 211, 220, "SHINE", 2)
    for x in (359, 800, 1300, 1700): p.grille(x, "MIDNIGHT")
    p.rect(1053, 78, 1066, 94, "ORANGE", 2, 3)
    for x in (535, 1431): p.doors(x, f="SKY", y0=76, top=None, g=(106, 192), gw=33, inset=17); p.circ(x+62, 150, 5.5, "YELLOW", 3); p.circ(x+92, 150, 5.5, "YELLOW", 3)
    p.roofhatch("MIDNIGHT"); p.roofbox(492, f="MIDNIGHT"); p.roofbox(1389, f="MIDNIGHT")
    star_end(p, "MIDNIGHT"); return "".join(p.o)

CAB376 = ("M2055,10 L176,10 C140,11 110,16 92,28 Q80,38 77,62 L64,214 Q60,240 60,262 V310 Q60,322 72,336 "
          "Q78,344 92,344 H158 L186,290 H262 L276,271 H2055Z")
def class376():
    p = Pen(); p.rail(); star_under(p, (239, 505), (1677, 1948)); p.coupler()
    p.path(CAB376, "MIDNIGHT", 12); p.clip(CAB376)
    p.path("M30,0 H100 Q90,40 84,72 H30Z", "MIDNIGHT")
    p.path("M30,66 H104 L82,186 H30Z", "INK"); p.path("M30,186 H84 Q74,250 92,286 H30Z", "YELLOW")
    p.rect(104, 68, 2060, 74, "ORANGE"); p.unclip()
    p.path("M82,186 H66", w=4); p.path("M84,186 Q74,250 90,284 H62", w=4)
    p.path(CAB376, w=9)
    for a, b in ((280, 562), (752, 1430), (1622, 1998)): p.rect(a, 98, b, 196, "BAND")
    for a, b in ((299, 454), (861, 997), (1030, 1164), (1198, 1331), (1828, 1985)): p.glass(a, 107, b, 188, slot=124)
    for a, b in ((483, 547), (770, 827), (1363, 1415), (1642, 1704), (1726, 1796)): p.glass(a, 107, b, 188)
    p.line(170, 12, 170, 288, 6); p.line(62, 288, 170, 288, 3.5); p.line(250, 271.5, 2055, 271.5, 6)
    p.path("M128,94 H168 V146 H124Z", "INK", 3); p.path("M134,104 H163 V140 H131Z", "GLASS")
    p.rect(132, 216, 146, 246, "MIDNIGHT", 4, 4); p.line(139, 222, 139, 240, 3, "SHINE")
    p.path("M173,77 H261 V270 H173", w=4.5); p.glass(188, 92, 246, 196, 2, 6, split=142); p.rect(214, 208, 220, 222, "SHINE", 2)
    for x in (355, 910, 1240, 1880): p.grille(x, "MIDNIGHT", 80)
    for x in (579, 1446):
        p.doors(x, 164, "SKY", 78, 271, None, (104, 196), 44, 18); p.button(x+171)
    p.roofbox(540, 246, "MIDNIGHT"); p.roofbox(1408, 246, "MIDNIGHT")
    p.line(1998, 12, 1998, 270, 5); p.bellows(2055, 56)
    if FOLLOW: p.path("M2111,10 H2600 V271 H2111Z", "MIDNIGHT", 9)
    return "".join(p.o)

CAB465 = ("M2154,8 L205,8 C176,9 140,24 124,48 Q114,64 109,86 L74,236 Q70,250 62,256 Q56,262 56,272 V306 Q56,314 66,314 "
          "H92 L100,334 H252 V286 H2154Z")
def class465():
    p = Pen(); p.rail(); p.path("M240,276 H2154 V300 H240Z", "INK")
    p.path("M640,280 H1690 V346 H660Z", "NAVY", 8)
    for i, x in enumerate(range(752, 1660, 104)): p.line(x, 292, x, 344, 4)
    p.rect(668, 306, 738, 330, "INK", 3); p.rect(766, 306, 844, 334, "STEEL", 3, 4)
    for x in range(778, 840, 12): p.line(x, 311, x, 329, 4)
    p.bogie(318, 588); p.bogie(1734, 2004); p.coupler()
    p.path(CAB465, "WHITE", 12); p.clip(CAB465)
    p.rect(120, 0, 2160, 48, "ROOF"); p.rect(130, 48, 2160, 55, "ORANGE")
    p.path("M2160,244 H470 Q360,250 262,290 H2160Z", "NAVY")
    p.path("M30,286 H256 V340 H30Z", "NAVY")
    p.path("M30,48 H156 Q144,56 138,84 L114,200 Q108,236 112,254 V322 H30Z", "YELLOW")      # yellow end
    p.path("M30,74 H121 L97,192 H30Z", "INK"); p.unclip()
    p.path("M156,52 Q144,58 138,84 L114,200 Q108,236 112,254 V322", w=4)
    p.path(CAB465, w=9)
    p.path("M80,216 H106 L104,244 H74Z", "INK", 4); p.circ(91, 230, 8, "WHITE")                              # head lamp
    p.line(262, 283, 2154, 283, 6)
    p.rect(170, 64, 262, 278, "WHITE", 0, 4.5); p.glass(188, 86, 244, 196, 12, 6, split=140); p.rect(196, 214, 202, 236, "INK", 2)
    for a, b in ((304, 602), (752, 1580), (1730, 2154)): p.rect(a, 92, b, 196, "BAND")
    for a, b in ((314, 348), (546, 580), (2070, 2106)): p.glass(a, 102, b, 188, 10)
    for a, b in ((368, 526), (768, 910), (930, 1072), (1092, 1236), (1256, 1400), (1420, 1562), (1744, 1884), (1904, 2048)):
        p.glass(a, 102, b, 188, 10, slot=124)
    p.rect(1080, 64, 1094, 80, "ORANGE", 2, 3)
    for x in (602, 1580):
        p.doors(x, 148, "PASTEL", 64, 278, None, (90, 198), 38, 19, step=False); p.button(x+156, 124)
    for x in (400, 900, 1300, 1800): p.path(f"M{x},14 V32 H{x+120} V14", "ROOF", 3.5); p.line(x+12, 23, x+108, 23, 3)
    p.bellows(2154, 56, 40, 300)
    if FOLLOW: p.path("M2210,8 H2700 V286 H2210Z", "WHITE", 9)
    return "".join(p.o)

CAB700 = ("M2090,10 L196,10 C168,11 146,18 132,36 L100,96 Q88,122 82,150 L62,226 Q54,254 52,284 V318 Q52,328 62,332 "
          "L84,342 H156 L190,300 H262 V282 H2090Z").replace("C168,11 146,18 132,36 L100,96 Q88,122 82,150 L62,226", "C164,11 142,24 126,52 C104,90 88,128 80,160 L62,226")
def class700():
    p = Pen(); p.rail(); p.path("M256,276 H2090 V304 H256Z", "INK")
    def wheels(a, b):                       # this bogie has its frame inside the wheels
        p.path(f"M{a-10},296 H{b+10} V330 H{a-10}Z", "STEEL", 6)
        p.path(f"M{(a+b)/2-46},284 H{(a+b)/2+46} L{(a+b)/2+36},306 H{(a+b)/2-36}Z", "STEEL", 5)
        for x in (a, b):
            p.circ(x, 341, 43, "INK"); p.circ(x, 341, 34, "STEEL"); p.circ(x, 341, 29, "INK"); p.circ(x, 341, 24, "SHINE")
            p.circ(x, 341, 9, "STEEL", 4)
            for dx, dy in ((0,-17),(0,17),(-17,0),(17,0)): p.circ(x+dx, 341+dy, 2.6, "INK")
        p.line(a+54, 346, b-54, 346, 6)
    p.box(560, 640, 350, "vent"); p.box(656, 1010, 336, "panels"); p.box(1026, 1290, 352, "panels"); p.box(1306, 1400, 340, "louvre"); p.box(1416, 1570, 346)
    wheels(236, 456); wheels(1712, 1932); p.coupler()
    p.path(CAB700, "PALE", 12); p.clip(CAB700)
    p.rect(120, 0, 2100, 36, "STEEL")
    p.path("M130,36 H470 L330,284 H40 V200Z", "WHITE")                                    # white front and flash
    p.path("M1836,284 L1960,36 H2060 L1936,284Z", "WHITE")
    p.path("M110,-4 H200 Q176,30 160,60 L122,150 Q112,176 104,186 H30 V90Z", "INK")            # windscreen mask
    p.path("M30,184 H104 L96,212 H30Z", "YELLOW"); p.rect(262, 270, 2100, 284, "STEEL"); p.unclip()
    p.path("M66,206 L112,196 L122,204 L108,226 L60,232Z", "INK", 4); p.path("M76,214 L102,207 L98,218 L74,222Z", "WHITE")   # head lamp
    p.path("M144,54 Q118,96 102,146 L111,146 Q124,104 146,68Z", "SHINE")
    p.path(CAB700, w=9)
    p.line(168, 36, 2090, 36, 4); p.line(262, 280, 2090, 280, 6); p.line(56, 296, 190, 296, 3.5)
    p.rect(200, 52, 274, 272, "WHITE", 0, 4.5); p.glass(218, 98, 252, 172, 3, 6); p.rect(222, 190, 228, 208, "INK", 2)
    p.rect(300, 48, 1330, 56, "YELLOW")
    for a, b in ((364, 512), (858, 1069), (1116, 1328), (1673, 1822), (1865, 2014)): p.glass(a, 98, b, 188, 16, 6)
    p.rect(1086, 64, 1099, 80, "ORANGE", 2, 3)
    for x in (607, 1426):
        p.doors(x, 152, "PASTEL", 62, 274, None, (86, 190), 40, 16, step=False); p.button(x+160, 126)
    p.path("M850,8 L862,-10 H1310 L1322,8Z", "ROOF", 7)
    for x in range(880, 1300, 60): p.line(x, -1, x+36, -1, 3)
    p.bellows(2090, 40, 30, 284)
    if FOLLOW: p.path("M2130,10 H2700 V282 H2130Z", "PALE", 9)
    return "".join(p.o)

def pullman_shapes(p, x):
    """One Pullman coach, 2010 units long, left end at x."""
    X = lambda v: x+v
    p.path(f"M{X(60)},276 H{X(1950)} V292 H{X(60)}Z", "INK")
    p.path(f"M{X(640)},290 L{X(760)},340 H{X(1250)} L{X(1370)},290", w=9)                       # truss rods
    for a in (760, 1005, 1250): p.line(X(a), 290, X(a), 338, 7)
    p.box(X(820), X(960), 332, "panels", 290); p.box(X(1060), X(1200), 332, "panels", 290)
    for a in (250, 1516):
        p.bogie(X(a), X(a+244), 46)
    for a in (-22, 2010): p.rect(X(a), 40, X(a+22), 270, "STEEL", 2, 6)
    for a in (-52, 2010-30): p.rect(X(a), 284, X(a+82), 298, "INK", 3)          # the coupling
    body = f"M{X(0)},276 V44 C{X(10)},18 {X(50)},2 {X(120)},0 H{X(1890)} C{X(1960)},2 {X(2000)},18 {X(2010)},44 V276Z"
    p.path(body, "UMBER", 12); p.clip(body)
    p.rect(X(-5), -5, X(2015), 42, "ROOF"); p.rect(X(-5), 74, X(2015), 184, "IVORY"); p.unclip()
    p.line(X(4), 42, X(2006), 42, 6)
    for y in (52, 262): p.line(X(140), y, X(1870), y, 3, "YELLOW")
    p.line(X(4), 184, X(2006), 184, 4); p.line(X(4), 74, X(2006), 74, 4)
    for a in range(200, 1900, 170): p.rect(X(a), 12, X(a+46), 26, "ROOF", 5, 4)
    for a in (32, 1900):                                                                         # end doors
        p.rect(X(a), 50, X(a+78), 272, "UMBER", 3, 5); p.rect(X(a+4), 74, X(a+74), 184, "IVORY")
        p.glass(X(a+18), 86, X(a+60), 174, 4, 5); p.line(X(a+68), 198, X(a+68), 226, 4, "YELLOW")
    for a in (168, 1842):                                                                        # oval window
        p.o.append(f'<ellipse cx="{X(a)}" cy="129" rx="23" ry="36" fill="#7b8393" stroke="#14161c" stroke-width="6"/>')
        p.line(X(a), 96, X(a), 162, 3); p.line(X(a-21), 129, X(a+21), 129, 3)
    for i in range(8):                                                                           # saloon windows and lamps
        a = 222+i*199
        p.rect(X(a), 82, X(a+158), 176, "GLASS", 6, 6); p.line(X(a+3), 104, X(a+155), 104, 4)
        L_, R_ = X(a+4), X(a+154)
        p.path(f"M{L_},106 H{L_+24} Q{L_+20},146 {L_},158Z", "IVORY"); p.path(f"M{R_},106 H{R_-24} Q{R_-20},146 {R_},158Z", "IVORY")
        m = X(a+79)
        p.path(f"M{m-13},142 L{m-7},122 H{m+7} L{m+13},142Z", "ORANGE", 3); p.rect(m-2, 143, m+2, 158, "YELLOW"); p.rect(m-34, 159, m+34, 173, "WHITE")
    for a in (560, 1450): p.line(X(a-60), 222, X(a+60), 222, 4, "YELLOW"); p.line(X(a-34), 236, X(a+34), 236, 3, "YELLOW")
    p.path(body, w=9)

PULLMAN_AT = 2042            # the first Pullman coach starts where the engine ends

def pullman():
    """A Class 67 diesel and the coaches. Steam trips are a special train with their own engine (Clan Line)."""
    spec = importlib.util.spec_from_file_location("batch5", pathlib.Path(__file__).parent/"batches/5-midlands-west/drawings.py")
    batch = importlib.util.module_from_spec(spec); spec.loader.exec_module(batch)
    p = Pen(); p.rail(-30, 7600); p.link(1960, 2010, 290)
    engine = batch.class67(body="RED", roof="STEEL", low="STEEL", nose="RED", follow=False, rail=False)
    p.o.append(engine.replace('id="c', 'id="loco').replace("url(#c", "url(#loco"))     # its own clip names
    pullman_shapes(p, PULLMAN_AT)
    if FOLLOW: pullman_shapes(p, PULLMAN_AT+2064)
    return "".join(p.o)

def clan_line():
    p = Pen(); p.rail(-30, 5200)
    G_, S = "GREEN", "SHINE"
    # ---- frames behind the wheels
    p.path("M36,250 H150 L190,208 H1384 V262 H1290 L1240,300 H1050 L1010,318 H70 L36,296Z", "INK", 6)
    # ---- boiler and firebox
    p.path("M430,0 H965 L1194,-6 V232 H1000 L960,196 H430Z", G_, 9)
    p.path("M138,6 Q138,0 146,0 H430 V196 H138Z", "BAND", 9)                                      # smokebox
    p.path("M262,2 Q276,-8 270,-13 H322 Q318,-8 334,2Z", "INK", 8); p.rect(254, -20, 340, -11, "BAND", 4, 6)   # chimney
    p.path("M826,2 Q828,-16 848,-16 H890 Q906,-16 908,2Z", G_, 6)                                 # valve casing
    for x in (858, 878): p.rect(x-4, -31, x+4, -16, "YELLOW", 2, 4)                                  # safety valves
    for x in (432, 584, 736, 960): p.line(x, 4, x, 192, 4, "ORANGE")
    p.line(150, 66, 1188, 66, 4, "YELLOW")
    for x in range(985, 1185, 40): p.circ(x, 52, 5, "INK")
    p.path("M965,196 L1194,144", w=5)
    # nameplate
    p.rect(612, 119, 796, 135, "RED", 2, 5); p.circ(704, 127, 36, "YELLOW", 5); p.circ(704, 127, 25, "WHITE", 4)
    p.path("M690,136 h28 l-5,8 h-18Z M702,134 V114 l16,16Z", "BLUE", 0)
    p.line(626, 127, 658, 127, 3, "YELLOW"); p.line(750, 127, 782, 127, 3, "YELLOW")
    # running plate
    p.path("M172,205 L128,262 H240 V205Z", "INK", 6); p.path("M150,196 H1194 V212 H172 L128,262 H30 V250 H118Z", "BAND", 6)
    # ---- wheels
    def wheel(x, r, holes):
        import math
        c = 384-r; p.circ(x, c, r, "INK"); p.circ(x, c, r-4, "ROOF"); p.circ(x, c, r-11, "INK"); p.circ(x, c, r-15, G_)
        for i in range(holes):
            t = 2*math.pi*(i+.5)/holes; q = (r-15)*.66
            p.circ(x+q*math.cos(t), c+q*math.sin(t), (r-15)*.17, "INK")
        p.circ(x, c, (r-15)*.26, "INK"); p.circ(x, c, (r-15)*.13, S)
    for x in (130, 315): wheel(x, 47, 8)
    wheel(1238, 54, 8)
    for x in (483, 707, 931): wheel(x, 94, 11)
    p.path("M1178,296 H1298 L1290,314 H1262 L1256,346 H1220 L1214,314 H1186Z", "STEEL", 6); p.circ(1238, 330, 9, S, 4)          # trailing truck
    for x in (595, 819): p.rect(x-9, 262, x+9, 352, "INK", 4)
    # ---- cylinder, rods
    p.rect(166, 216, 284, 304, G_, 8, 7); p.line(180, 236, 270, 236, 3, "ORANGE"); p.line(180, 290, 270, 290, 3, "ORANGE")
    p.rect(284, 226, 302, 248, "STEEL", 3, 5); p.rect(284, 262, 304, 296, "STEEL", 3, 5)
    def rod(x0, y0, x1, y1, w): p.line(x0, y0, x1, y1, w+7); p.line(x0, y0, x1, y1, w, "ROOF")
    rod(306, 280, 440, 280, 6); rod(306, 258, 446, 258, 7); rod(302, 238, 560, 238, 5)
    rod(483, 316, 931, 316, 11); rod(420, 276, 707, 312, 11); rod(566, 238, 707, 300, 6); rod(420, 280, 420, 330, 6)
    p.rect(402, 262, 440, 298, "STEEL", 4, 5)
    p.path("M548,206 H584 L580,256 H556Z", "STEEL", 5)
    for x, y, r in ((483, 316, 12), (707, 314, 17), (931, 316, 12), (420, 280, 7), (566, 238, 7)): p.circ(x, y, r, S, 5)
    # ---- smoke deflector
    p.path("M76,200 V84 Q78,46 122,43 H306 Q316,44 316,54 V200Z", "INK", 6)
    p.path("M90,190 V88 Q92,58 124,56 H302 V190Z", G_, 0); p.path("M98,182 V92 Q100,66 126,64 H294 V182Z", "none")
    p.o.append('<path d="M100,180 V92 Q102,68 126,66 H292 V180Z" fill="none" stroke="#ff7733" stroke-width="4"/>')
    for y in (96, 150): p.rect(94, y, 108, y+16, "INK", 3); 
    p.line(196, 160, 256, 160, 6)
    # ---- front: beam, buffer, lamp, steps
    p.rect(28, 262, 60, 300, "RED", 2, 6); p.rect(8, 273, 28, 287, "STEEL", 2, 5); p.rect(-4, 258, 8, 302, "ROOF", 4, 6)
    p.circ(62, 236, 14, "WHITE", 6); p.line(62, 250, 62, 262, 6); p.path("M70,312 V340 H52", w=6)
    # ---- cab
    p.path("M1186,-6 Q1186,-14 1200,-16 H1398 L1392,18 V232 H1190Z", G_, 9)
    p.line(1186, 8, 1392, 8, 5)
    p.glass(1262, 58, 1352, 118, 4, 7, shine=False); p.line(1308, 60, 1308, 116, 6); p.rect(1358, 60, 1376, 116, "INK", 3)
    p.path("M1208,30 L1226,38 V104 L1210,86Z", "GLASS", 5)
    p.o.append('<rect x="1204" y="134" width="174" height="84" rx="8" fill="none" stroke="#ff7733" stroke-width="4"/>')
    p.text(1291, 192, "35028", 44, "WHITE")
    p.line(1352, 240, 1352, 336, 6); p.line(1390, 232, 1390, 336, 6); p.line(1344, 292, 1396, 292, 9); p.line(1344, 336, 1396, 336, 9)
    # ---- tender
    T = 1448
    p.path(f"M{T-20},262 H2140 V318 H2090 L2074,300 H{T+8} V330 H{T-20}Z", "INK", 6)
    for x in (1556, 1776, 1992): wheel(x, 55, 8)
    for x in (1556, 1776, 1992):
        p.path(f"M{x-64},292 H{x+64} L{x+52},304 H{x+24} L{x+18},340 H{x-18} L{x-24},304 H{x-52}Z", "STEEL", 5); p.circ(x, 326, 8, S, 4)
    p.path(f"M{T-26},-12 H1560 Q1590,14 1640,16 H1890 V90 H{T+20} V40 H{T-14}Z", G_, 8)
    p.path("M1500,14 L1540,-8 L1590,-22 L1640,-10 L1700,-26 L1760,-10 L1820,-18 L1870,14Z", "INK", 5)
    for x, y in ((1625, 0), (1690, -10), (1750, 2), (1815, -4)): p.path(f"M{x},{y} l12,-6 l8,8 l-10,7Z", "SHINE")
    p.path(f"M{T-26},-12 H1560 Q1590,14 1640,16 H1890 V90 H{T+20}", w=8)
    p.rect(1890, 18, 2010, 92, "BAND", 4, 7); p.path("M2030,82 V56 Q2032,48 2044,48 H2110 Q2120,50 2120,62 V262", w=7)
    p.rect(T, 82, 2118, 268, G_, 6, 9)
    p.o.append(f'<rect x="{T+22}" y="104" width="{2118-T-44}" height="142" rx="12" fill="none" stroke="#ff7733" stroke-width="5"/>')
    p.rect(1398, 120, 1444, 262, "INK", 3); p.line(1412, 70, 1412, 262, 6)
    p.rect(2140, 268, 2160, 284, "STEEL", 2, 5); p.rect(2160, 254, 2172, 298, "ROOF", 4, 6)
    p.rail(-30, 5200)
    if FOLLOW: pullman_shapes(p, 2210)
    return "".join(p.o)

# ---- trains that are not local: Avanti, Northern, Eurostar ---------------------
def _slab(p, body, f):
    """Start a body: outline and base colour, then draw inside it. End with p.unclip() and p.path(body, w=9)."""
    p.path(body, f, 12); p.clip(body)

def _panto(p, x):
    """Roof well and folded current collector."""
    p.line(x, 16, x+96, -10, 7); p.line(x+96, -10, x+20, -26, 7); p.line(x-4, -26, x+52, -26, 9); p.rect(x-14, 14, x+130, 28, "STEEL", 3, 5)

CAB390 = ("M2510,28 L430,28 C330,29 246,50 188,94 L98,186 C66,218 52,244 52,272 V312 Q52,330 70,336 L104,344 H208 L238,292 H2510Z")
def class390():
    p = Pen(); p.rail(); p.path("M236,278 H2510 V306 H236Z", "INK")
    p.box(716, 900, 350, "louvre"); p.box(916, 1180, 346, "panels"); p.box(1196, 1310, 354, "fan"); p.box(1326, 1600, 346, "panels"); p.box(1616, 1830, 350, "louvre")
    p.bogie(330, 600); p.bogie(1990, 2260)
    _slab(p, CAB390, "WHITE")
    p.path("M20,20 H880 L720,300 H20Z", "MIDNIGHT")                                             # dark blue front
    p.path("M880,20 H980 L820,300 H720Z", "PALE")
    p.rect(170, 0, 2520, 62, "BAND"); p.path("M300,62 H2520 V69 H290Z", "ORANGE")
    p.path("M20,10 H400 C318,40 272,72 244,104 L150,214 L30,226Z", "INK")                          # windscreen
    p.path("M20,214 H150 C172,250 176,290 164,350 H20Z", "YELLOW"); p.path("M20,316 H166 L172,296 H260 V350 H20Z", "BAND")
    p.path("M196,94 C232,66 262,54 300,46 L262,82 L168,190 H110Z", "GLASS"); p.path("M214,84 L248,66 L142,190 H118Z", "SHINE")
    p.unclip()
    p.path("M150,214 C172,250 176,284 166,316", w=5); p.path("M84,202 L170,194 L186,212 L152,242 L74,234Z", "INK", 4); p.path("M98,212 L156,206 L162,214 L142,230 L96,226Z", "WHITE")
    p.line(54, 316, 216, 316, 4); p.path(CAB390, w=9)
    p.path("M302,96 Q306,88 316,88 H348 V188 H292 Q286,188 287,180Z", "GLASS", 6); p.path("M318,92 h16 l-20,92 h-16Z", "SHINE")
    p.rect(448, 82, 532, 278, "MIDNIGHT", 6, 5); p.glass(470, 100, 510, 186, 10, 5); p.rect(462, 206, 468, 226, "SHINE", 2)
    for i in range(9): x = 640+i*184; p.glass(x, 104, x+118, 190, 14, 6)
    p.rect(2330, 78, 2426, 282, "BAND", 6, 6); p.glass(2356, 98, 2400, 186, 8, 5); p.button(2300, 130)
    p.line(238, 283, 2510, 283, 6)
    for x in (1000, 1700): p.path(f"M{x},22 L{x+14},6 H{x+330} L{x+344},22Z", "STEEL", 6)
    p.bellows(2510, 50, 44, 286)
    if FOLLOW: p.path("M2560,28 H3200 V292 H2560Z", "WHITE", 9)
    return "".join(p.o)

CAB805 = ("M2600,12 L560,12 C440,13 352,32 290,70 L120,192 C76,224 52,250 52,280 V314 Q52,330 72,336 L108,344 H222 L250,296 H2600Z")
def class805():
    p = Pen(); p.rail(); p.path("M246,282 H2600 V306 H246Z", "INK")
    p.box(760, 940, 350, "panels"); p.box(956, 1250, 354, "louvre"); p.box(1266, 1380, 354, "fan"); p.box(1396, 1640, 350, "panels"); p.box(1656, 1830, 342, "vent")
    p.bogie(390, 650); p.bogie(2020, 2280)
    _slab(p, CAB805, "PALE")
    p.path("M20,0 H1200 L1040,310 H20Z", "MIDNIGHT"); p.path("M1200,0 H1290 L1130,310 H1040Z", "BAND"); p.path("M1290,0 H1350 L1190,310 H1130Z", "ORANGE")
    p.rect(420, 0, 2610, 48, "BAND"); p.path("M20,312 H176 V306 H280 V350 H20Z", "BAND")
    p.path("M20,0 H520 C424,26 372,50 336,76 L196,190 L20,206Z", "INK")
    p.path("M286,80 C330,54 372,40 420,34 L340,72 L206,180 H138Z", "GLASS"); p.path("M312,64 L354,46 L186,180 H156Z", "SHINE")
    p.unclip()
    p.path("M196,190 L336,76 C372,50 424,26 500,14", w=9); p.o.append('<path d="M196,192 L336,78 C372,52 420,30 480,18" fill="none" stroke="#ffd02e" stroke-width="7"/>')
    p.path("M98,214 L204,196 L222,208 L176,232 L88,232Z", "INK", 4); p.path("M116,218 L196,204 L170,224 L112,226Z", "WHITE")
    p.path("M52,276 Q110,262 168,276 L176,316", w=4); p.line(54, 314, 232, 314, 5); p.path(CAB805, w=9)
    p.path("M402,100 Q408,92 418,92 H462 V178 H376 Q368,178 372,168Z", "GLASS", 6); p.path("M424,96 h16 l-26,78 h-16Z", "SHINE")
    p.rect(560, 72, 656, 282, "MIDNIGHT", 6, 5); p.glass(586, 94, 630, 184, 8, 5); p.button(674, 130)
    for i in range(8): x = 742+i*200; p.glass(x, 98, x+150, 186, 14, 6)
    p.rect(2400, 72, 2496, 282, "BAND", 6, 6); p.glass(2426, 94, 2470, 184, 8, 5); p.button(2370, 130)
    p.line(250, 287, 2600, 287, 6)
    for x in (900, 1600): p.path(f"M{x},6 L{x+12},-8 H{x+300} L{x+312},6Z", "STEEL", 6)
    p.bellows(2600, 40, 30, 290)
    if FOLLOW: p.path("M2640,12 H3300 V296 H2640Z", "PALE", 9)
    return "".join(p.o)

CAB195 = ("M2396,10 L250,10 C206,11 180,24 164,52 L82,196 C64,226 56,250 56,276 V322 Q56,334 68,338 L88,344 H176 L206,292 H2396Z")
def class195():
    p = Pen(); p.rail(); p.path("M200,276 H2396 V302 H200Z", "INK")
    p.box(660, 800, 346, "vent"); p.box(816, 1100, 352, "panels"); p.box(1116, 1240, 354, "fan"); p.box(1256, 1420, 352, "louvre"); p.box(1436, 1700, 344, "panels")
    p.bogie(300, 530); p.bogie(1890, 2120); p.coupler()
    _slab(p, CAB195, "WHITE")
    p.rect(480, 262, 2410, 296, "PALE"); p.path("M20,-5 H700 C690,120 640,230 500,300 H20Z", "MIDNIGHT")
    p.rect(180, 0, 2410, 40, "STEEL")
    p.path("M20,0 H214 C200,20 192,34 184,50 L108,190 H20Z", "INK"); p.path("M20,190 H124 L104,306 H20Z", "YELLOW")
    p.path("M150,-4 H262 Q214,14 196,44 H150Z", "YELLOW"); p.path("M20,306 H104 V299 H230 V350 H20Z", "BAND")
    p.path("M20,190 H124 L104,306 V350 H20Z", w=4); p.unclip()
    p.path("M80,206 L112,198 L118,212 L104,232 L72,232Z", "INK", 4); p.circ(94, 217, 7, "WHITE"); p.path(CAB195, w=9)
    p.line(196, 40, 2396, 40, 4)
    p.path("M206,96 Q210,88 220,88 H262 V184 H172 Q164,184 168,174Z", "GLASS", 6); p.path("M228,92 h14 l-30,88 h-14Z", "SHINE")
    for a, b in ((310, 440), (492, 622), (1060, 1192), (1240, 1372), (1424, 1556), (1812, 1942), (1988, 2118)): p.glass(a, 100, b, 188, 18, 6)
    p.glass(2170, 100, 2280, 188, 18, 6); p.display(874, 100, 1010, 188); p.path("M874,100 H1010 V188 H874Z", w=6)
    for x in (670, 1608):
        p.doors(x, 152, "MIDNIGHT", 72, 274, None, (94, 196), 38, 18)
        for q in (66, 86): p.circ(x+q, 232, 5.5, "YELLOW")
        p.button(x+160, 128)
    p.rect(1033, 60, 1046, 76, "ORANGE", 2, 3); p.line(206, 283, 2396, 283, 6)
    for x in (560, 1300, 1900): p.path(f"M{x},4 L{x+10},-8 H{x+230} L{x+240},4Z", "STEEL", 6)
    p.bellows(2396, 50, 30, 284)
    if FOLLOW: p.path("M2446,10 H3000 V292 H2446Z", "WHITE", 9)
    return "".join(p.o)

CAB156 = "M2284,276 V36 Q2282,12 2256,8 H96 Q66,10 60,40 L52,120 V326 Q52,334 60,334 H150 L166,292 H2284Z"
def class156():
    p = Pen(); p.rail(); p.path("M160,270 H2284 V298 H160Z", "INK")
    p.box(650, 760, 346, "vent"); p.box(776, 1040, 356, "louvre"); p.box(1056, 1170, 356, "fan"); p.tank(1190, 1250); p.box(1266, 1480, 350, "panels"); p.box(1496, 1640, 344, "louvre")
    p.bogie(280, 540); p.bogie(1880, 2140); p.coupler()
    p.rect(26, 52, 62, 268, "STEEL", 4, 8); p.line(38, 56, 38, 264, 4); p.line(49, 56, 49, 264, 4)
    _slab(p, CAB156, "WHITE")
    p.rect(420, 252, 2300, 280, "PALE"); p.path("M20,-5 H640 C630,110 560,220 420,300 H20Z", "MIDNIGHT")
    p.rect(20, -5, 2300, 44, "ROOF")
    p.path("M20,44 H92 V130 L84,196 H20Z", "INK"); p.path("M20,196 H84 L92,270 V350 H20Z", "YELLOW"); p.rect(20, 296, 180, 350, "BAND")
    p.path("M92,44 V130 L84,196 L92,270 V296", w=4); p.unclip()
    p.circ(74, 236, 9, "WHITE", 5); p.path(CAB156, w=9)
    p.line(58, 44, 2284, 44, 5); p.line(640, 58, 2270, 58, 5, "ORANGE")
    p.rect(114, 84, 168, 176, "GLASS", 5, 6); p.line(141, 86, 141, 174, 4); p.path("M120,90 h12 l-6,80 h-6Z", "SHINE")
    p.rect(196, 62, 306, 276, "WHITE", 4, 6); p.glass(222, 84, 280, 178, 6, 6); p.rect(214, 200, 220, 220, "INK", 2); p.button(322, 128)
    p.rect(372, 92, 1960, 184, "BAND", 8)
    for i in range(9):
        a = 386+i*174
        if i == 1: p.display(a, 100, a+152, 176)
        else: p.glass(a, 100, a+152, 176, 8, slot=118)
    for x, f in ((1000, "SKY"), (1034, "ROSE"), (1068, "YELLOW"), (1102, "SKY")): p.circ(x, 220, 10, f)
    p.rect(2010, 62, 2120, 276, "MIDNIGHT", 4, 6); p.glass(2036, 84, 2094, 178, 6, 6); p.button(1982, 128); p.glass(2160, 100, 2240, 176, 8, 6)
    p.line(166, 280, 2284, 280, 6)
    for x in (420, 900, 1380, 1860): p.rect(x, 12, x+130, 30, "ROOF", 5, 4)
    p.bellows(2284, 44, 34, 276)
    if FOLLOW: p.path("M2328,276 V36 Q2330,12 2356,8 H3000 V276Z", "WHITE", 9)
    return "".join(p.o)

CAB374 = ("M2570,-8 L560,-8 C450,-6 352,16 286,60 L150,160 C90,204 54,238 52,284 V320 Q54,338 76,342 L110,350 H232 L262,304 H2570Z")
def class374():
    p = Pen(); p.rail(); p.path("M258,284 H2570 V316 H258Z", "INK")
    p.box(760, 1020, 354, "panels"); p.box(1036, 1240, 354, "louvre"); p.box(1256, 1500, 354, "panels"); p.box(1516, 1640, 354, "fan"); p.box(1656, 1840, 354, "louvre")
    p.bogie(400, 650); p.bogie(2000, 2250)
    _slab(p, CAB374, "NAVY")
    p.path("M20,232 H2580 V320 H20Z", "ROOF"); p.path("M20,238 H300 L240,360 H20Z", "ROOF")
    p.path("M430,36 Q520,6 640,-20 H2580 V36Z", "MIDNIGHT"); p.rect(230, 226, 2580, 234, "YELLOW")
    p.path("M20,240 V-20 H520 C452,20 404,60 372,110 C340,160 306,214 240,240Z", "YELLOW")                  # yellow nose
    p.path("M150,160 L286,60 C352,16 440,-4 560,-8 L560,-20 H20 V160Z", "MIDNIGHT")
    p.path("M20,190 L150,150 L286,50 C330,20 372,4 420,2 C396,40 360,80 318,112 L214,176 L60,226Z", "INK")
    p.path("M206,132 L292,68 C326,44 352,32 384,26 C366,52 338,78 306,100 L212,158 L168,164Z", "GLASS"); p.path("M286,74 L322,50 L236,142 L206,158 L180,160Z", "SHINE")
    p.rect(20, 322, 270, 360, "BAND"); p.unclip()
    p.path("M106,220 L196,186 L212,196 L166,226 L98,238Z", "INK", 4); p.path("M120,222 L190,196 L160,218 L116,230Z", "WHITE")
    p.line(56, 322, 246, 322, 4); p.path("M60,252 Q140,240 240,240", w=4); p.path(CAB374, w=9)
    p.path("M430,80 Q438,70 450,70 H488 V156 H396 Q386,156 392,146Z", "GLASS", 6); p.path("M456,74 h14 l-28,78 h-14Z", "SHINE")
    p.rect(612, 48, 714, 288, "ROOF", 8, 6); p.glass(638, 72, 688, 168, 8, 6); p.button(732, 116)
    p.rect(790, 78, 2290, 172, "BAND", 10)
    for i in range(8): x = 804+i*186; p.glass(x, 88, x+164, 162, 12)
    p.rect(2360, 48, 2462, 288, "ROOF", 8, 6); p.glass(2386, 72, 2436, 168, 8, 6); p.button(2326, 116)
    p.line(262, 294, 2570, 294, 6)
    for x in (900, 1700): p.path(f"M{x},-14 L{x+12},-28 H{x+330} L{x+342},-14Z", "STEEL", 6)
    p.bellows(2570, 44, 14, 298)
    if FOLLOW: p.path("M2614,-8 H3300 V304 H2614Z", "NAVY", 9); p.rect(2620, 234, 3300, 300, "ROOF"); p.rect(2620, 226, 3300, 234, "YELLOW")
    return "".join(p.o)

def articulated(p, x, join, top, low, f, paint, wheels, r=46):
    """Two carriages of a TGV or a Eurostar. The first one has its own wheels next to the engine. The wheels at `join` carry
    the end of this carriage and the start of the next one. paint(p, x0): colours on a carriage that starts at x0."""
    if not FOLLOW: return
    p.bogie(x+wheels[0], x+wheels[1], r); p.bogie(join-130, join+130, r)
    for a, b, c in ((x, join-17, 1), (join+17, 5200, 2)):
        d = f"M{a},{low} V{top+14} Q{a},{top} {a+14},{top} H{b-14} Q{b},{top} {b},{top+14} V{low}Z"
        p.path(d, f, 12); p.clip(d); paint(p, a); p.unclip(); p.path(d, w=9)
    p.rect(join-20, top+36, join+20, low-10, "STEEL", 3, 6); p.line(join, top+42, join, low-16, 4)

CAB373 = ("M2215,8 L560,8 C470,10 396,30 330,70 L176,166 C110,206 62,232 54,276 L52,316 Q54,336 76,340 L110,348 H240 L270,300 H2215Z")
def class373():
    p = Pen(); p.rail(); p.path("M266,282 H2215 V312 H266Z", "INK")
    p.box(810, 1000, 354, "louvre"); p.box(1016, 1240, 354, "panels"); p.box(1256, 1440, 354, "louvre")
    p.bogie(400, 700); p.bogie(1560, 1860)
    _slab(p, CAB373, "NAVY")
    p.path("M20,250 H2230 V320 H20Z", "ROOF"); p.rect(250, 240, 2230, 250, "YELLOW")
    p.path("M20,254 V120 H250 L330,70 L372,92 C360,150 326,214 250,250Z", "YELLOW")
    p.path("M20,254 H250 L230,360 H20Z", "ROOF")
    p.path("M20,196 L176,156 L330,60 C392,24 440,10 492,10 C458,46 416,84 372,108 L236,184 L70,236Z", "INK")
    p.path("M260,124 L340,76 C378,54 408,42 438,36 C418,58 390,80 360,96 L262,152 L216,156Z", "GLASS"); p.path("M330,84 L366,64 L280,142 L262,152 L232,154Z", "SHINE")
    p.rect(20, 322, 280, 360, "BAND"); p.path("M420,40 Q500,20 600,0 H2230 V40Z", "MIDNIGHT"); p.unclip()
    p.path("M114,218 L206,188 L222,198 L176,224 L104,238Z", "INK", 4); p.path("M128,221 L200,198 L170,216 L122,230Z", "WHITE")
    p.line(58, 322, 254, 322, 4); p.path("M62,258 Q150,250 250,250", w=4); p.path(CAB373, w=9)
    p.path("M478,92 Q486,82 498,82 H536 V166 H444 Q434,166 440,156Z", "GLASS", 6); p.path("M504,86 h14 l-28,76 h-14Z", "SHINE")
    p.rect(590, 62, 690, 280, "NAVY", 6, 6); p.glass(614, 84, 666, 172, 8, 6); p.rect(606, 196, 612, 216, "WHITE", 2)
    for a, b in ((790, 1010), (1050, 1270), (1310, 1530), (1570, 1790)):                             # air grilles
        p.rect(a, 70, b, 150, "STEEL", 5, 6)
        for y in range(84, 145, 12): p.line(a+14, y, b-14, y, 4)
    p.rect(1900, 62, 2010, 280, "NAVY", 6, 6)
    p.line(270, 291, 2215, 291, 6)
    p.path("M900,4 L912,-10 H1500 L1512,4Z", "STEEL", 6); _panto(p, 1700)
    p.bellows(2215, 34, 34, 292)
    if FOLLOW:
        def paint(p, x): p.rect(x, 250, 5200, 310, "ROOF"); p.rect(x, 240, 5200, 250, "YELLOW")
        articulated(p, 2249, 4119, 8, 300, "NAVY", paint, (71, 331))      # the app mirrors the first carriage to make the second one
        p.rect(2290, 62, 2390, 280, "ROOF", 6, 6)
        for a in range(2420, 5000, 190):
            if not 3930 < a < 4140: p.glass(a, 88, a+150, 172, 12, 6)
    return "".join(p.o)

# The background is a colour of the operator (sources: README.md) that is different from the train body.
# name: (shapes, title, background ink, title ink, portrait (scale, tx), landscape (scale, tx), cut-out x0, x1)
TRAINS = {
    "class378-overground":  (class378,  "Whitechapel",   "ORANGE", "WHITE", (1.50, 62),  (1.38, 88), 0, 2112),
    "class377-southern":    (class377,  "Brighton",   "WHITE",  "GREEN", (1.50, 62),  (1.38, 88), 0, 2112),
    "class465-southeastern":(class465,  "Dartford", "BLUE",   "WHITE", (1.42, 66),  (1.18, 90), 0, 2202),
    "class375-southeastern":(class375,  "Dover", "YELLOW", "INK",   (1.50, 62),  (1.38, 88), 0, 2112),
    "class376-southeastern":(class376,  "Greenwich", "PASTEL", "INK",   (1.45, 64),  (1.27, 88), 0, 2117),
    "class700-thameslink":  (class700,  "Bedford",   "ROSE",   "WHITE", (1.45, 64),  (1.16, 90), 0, 2128),
    "clan-line":            (clan_line, "Clan Line",  "IVORY",  "INK",   (1.36, 84),  (0.80, 70), -14, 2184),
    "british-pullman":      (pullman,   "Pullman",    "YELLOW", "INK",   (0.266, 66), (0.42, 92), -14, 4070),
}

# More trains.
AWAY = {
    "class390-avanti":      (class390,  "Oxenholme",  "ORANGE", "WHITE", (1.45, 62),  (1.08, 88), 0, 2562),
    "class805-avanti":      (class805,  "Holyhead",   "ORANGE", "WHITE", (1.40, 62),  (1.06, 88), 0, 2642),
    "class195-northern":    (class195,  "Windermere", "YELLOW", "INK",   (1.45, 62),  (1.14, 88), 0, 2448),
    "class156-northern":    (class156,  "Ulverston",  "YELLOW", "INK",   (1.45, 62),  (1.18, 88), 0, 2330),
    "class374-eurostar":    (class374,  "Paris",      "PASTEL", "INK",   (1.36, 62),  (1.04, 88), 0, 2616),
    "class373-eurostar":    (class373,  "Eurostar",   "WHITE",  "BLUE",  (1.36, 62),  (1.14, 88), 0, 2251),
}
