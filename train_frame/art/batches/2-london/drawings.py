"""Batch 2: the other main line stations of London. Six new shapes and eleven versions. 1 unit = 1 cm, rail top at y = 384."""
import trains as T
from icons import WB, WT, Y0, Y1, _door, _window
from shapes.aventra import CUT as AVENTRA_CUT, aventra
from shapes.desiro_uk import CUT as DESIRO_CUT, CUT_LONG, desiro_uk
from shapes.dtrain import CUT as DTRAIN_CUT, dtrain
from shapes.electrostar import electrostar
from shapes.flirt import CUT as FLIRT_CUT, flirt
from shapes.networker_turbo import CUT as NETWORKER_CUT, networker_turbo
from shapes.sprinter158 import CUT as SPRINTER_CUT, sprinter158
from shapes.turbostar import CUT as TURBO_CUT, turbostar
from trainart import C, Pen

# ---- South Western Railway: dark blue in front, light grey behind, yellow edge round the front --------------
def _swr(x, edge):
    """Dark blue to about x, with a sloping end, and along the bottom. edge: yellow side of the front, or None."""
    def paint(p):
        p.path(f"M20,0 H{x+90} L{x-60},300 H20Z", "MIDNIGHT"); p.rect(20, 252, 2600, 300, "MIDNIGHT"); p.rect(204, 254, 2600, 260, "YELLOW")
        if edge: p.path(edge, "YELLOW")
    return paint
SWR_EDGE = "M20,0 H262 C240,40 222,110 206,186 L190,300 H20Z"
def class444():
    return desiro_uk(body="ROOF", cab_door="MIDNIGHT", door=("ROOF", "MIDNIGHT"), band=None, long=True, roof="SHINE", detail="WHITE",
                     gangway_low="YELLOW", paint=_swr(1120, SWR_EDGE))
def class450():
    return desiro_uk(body="ROOF", cab_door="MIDNIGHT", door=("ROOF", "MIDNIGHT"), band=None, roof="SHINE", detail="WHITE",
                     gangway_low="YELLOW", paint=_swr(1090, SWR_EDGE))
def class158():
    return sprinter158(body="ROOF", door=("ROOF", "MIDNIGHT"), roof="SHINE", detail="WHITE", gangway="YELLOW", paint=_swr(1260, None))
def class484():
    return dtrain(body="ROOF", front="MIDNIGHT", door=("ROOF", "ROOF", "MIDNIGHT", "MIDNIGHT"), roof="ROOF", detail="WHITE", paint=_swr(1130, None))

# ---- c2c ---------------------------------------------------------------------------------------------------
def class357():
    """The body of the Class 376: an Electrostar with no door in the front."""
    p = Pen(); B = T.CAB376; p.rail(); T.star_under(p, (239, 505), (1677, 1948)); p.coupler()
    p.path(B, "WHITE", 12); p.clip(B); p.rect(168, 0, 2060, 68, "ROOF"); p.rect(104, 68, 2060, 74, "ORANGE")
    p.path("M30,0 H190 Q160,40 150,74 H30Z", "WHITE"); p.path("M30,58 H106 L82,186 H30Z", "INK"); p.path("M30,186 H84 Q74,250 92,286 H30Z", "YELLOW"); p.unclip()
    p.path("M82,186 H66", w=4); p.path("M84,186 Q74,250 90,284 H62", w=4); p.path(B, w=9)
    for a, b in ((280, 562), (752, 1430), (1622, 1998)): p.rect(a, 98, b, 196, "BAND")
    for a, b in ((299, 410), (426, 547), (770, 916), (934, 1080), (1262, 1408), (1642, 1788), (1806, 1980)): p.glass(a, 107, b, 188, 6)
    p.display(1098, 107, 1244, 188)
    p.line(170, 12, 170, 288, 6); p.line(62, 288, 170, 288, 3.5); p.line(250, 271.5, 2055, 271.5, 6)
    p.path("M128,94 H168 V146 H124Z", "INK", 3); p.path("M134,104 H163 V140 H131Z", "GLASS"); p.circ(119, 226, 9.5, "WHITE", 3)
    p.path("M173,77 H261 V270 H173", w=4.5); p.glass(188, 92, 246, 196, 2, 6, split=142); p.rect(214, 208, 220, 222, "INK", 2)
    for x in (910, 1240, 1880): p.grille(x, "WHITE", 80)
    for x in (579, 1446): p.doors(x, 156, "MIDNIGHT", 78, 271, None, (104, 196), 40, 18); p.button(x+162)
    p.roofbox(540, 246, "ROOF"); p.roofbox(1408, 246, "ROOF"); p.line(1998, 12, 1998, 270, 5); p.bellows(2055, 56)
    if T.FOLLOW: p.path("M2111,10 H2700 V271 H2111Z", "WHITE", 9); p.rect(2116, 14, 2700, 68, "ROOF"); p.rect(2170, 98, 2700, 196, "BAND")
    return "".join(p.o)

def _yellow_nose(svg):
    """The yellow panel below the windscreen of the Class 720. The shape has the colour of the edge there."""
    old, new = Pen(), Pen(); old.path("M20,226 H89 L78,262 H20Z", "ROSE"); new.path("M20,200 H98 L78,262 H20Z", "YELLOW")
    head, tail = old.o[0].split(C["ROSE"]); i = svg.index(head); j = svg.index(tail, i+len(head))+len(tail)
    return svg[:i]+new.o[0]+svg[j:]
def class720_c2c(): return _yellow_nose(aventra(band="BAND", edge="ROSE", door="ROSE", skirt="WHITE", band_top=70))

# ---- Greater Anglia: white with red doors, a red edge round the windscreen and red corners ---------------------
def class720_ga():
    def paint(p): p.path("M480,292 L640,224 V292Z M1410,292 L1566,224 V292Z", "RED")
    return _yellow_nose(aventra(band="BAND", edge="RED", door="RED", skirt="WHITE", low="ROOF", band_top=70, paint=paint))
def _ga_flirt(**more):
    def paint(p):
        p.path("M1094,210 H2040 V340 H1094Z", "ROOF"); p.path("M560,340 L650,262 L900,206 V340Z M1880,340 L1960,262 H2040 V340Z", "RED")
    return flirt(band=None, nose="YELLOW", skirt="WHITE", paint=paint, **more)
def class745(): return _ga_flirt()
def class755(): return _ga_flirt(power=True, power_ink="ROOF")

# ---- Chiltern: the 165 is white with blue round the windows, the 168 is silver with thin lines -----------------------
def class165_chiltern():
    def paint(p): p.path("M176,60 H2430 V206 H262 L232,240Z", "NAVY"); p.rect(262, 212, 2430, 219, "STEEL")
    return networker_turbo(body="WHITE", door="ROOF", band=None, line="SKY", skirt="WHITE", cab_door="NAVY", detail="WHITE", edge="WHITE", paint=paint)
def class168():
    def paint(p): p.rect(200, 214, 2430, 222, "NAVY")
    return turbostar(body="ROOF", door="ROOF", line="SKY", paint=paint)

def class68():
    end = 2062; B = ("M470,20 C372,22 300,34 252,58 L150,166 Q80,206 66,250 V322 Q66,336 80,340 H190 L216,300 H1846 L1872,340 H1982 "
                     "Q1996,336 1996,322 V250 Q1982,206 1912,166 L1810,58 C1762,34 1690,22 1592,20Z")
    p = Pen(); p.rail(); p.path("M206,290 H1856 V312 H206Z", "INK"); p.box(790, 1270, 362); p.line(800, 326, 1260, 326, 4); p.line(1030, 286, 1030, 358, 4)
    p.bogie(360, 640, 55); p.bogie(1422, 1702, 55)
    if T.FOLLOW:                                                                                   # the first coach
        x = 2086; p.link(x-60, x+30, 284); p.bogie(x+190, x+450); p.path(f"M{x+20},278 H{x+1500} V302 H{x+20}Z", "INK"); p.path(f"M{x},12 H{x+1500} V292 H{x}Z", "MIDNIGHT", 9)
        p.rect(x+5, 17, x+1500, 48, "STEEL"); p.rect(x+50, 68, x+142, 280, "BLUE", 6, 5); p.glass(x+74, 90, x+118, 184, 8, 5)
        for i in range(5): p.glass(x+190+i*200, 98, x+350+i*200, 186, 12, 6)
    for s, x in ((1, 24), (-1, 2038)): q = sorted((x, x+s*44)); p.rect(q[0], 276, q[1], 292, "STEEL", 2, 5); q = sorted((x-s*8, x+s*3)); p.rect(q[0], 260, q[1], 308, "ROOF", 4, 5)
    p.path(B, "MIDNIGHT", 12); p.clip(B); p.rect(40, 0, end, 48, "STEEL"); p.rect(40, 0, 560, 300, "BLUE"); p.rect(1502, 0, end, 300, "BLUE")
    p.rect(1160, 48, 1230, 300, "PASTEL"); p.rect(1470, 48, 1502, 300, "PASTEL"); p.rect(300, 44, 1762, 50, "ORANGE")
    for m in (0, 1):
        t = (lambda x: end-x) if m else (lambda x: x)
        p.path(f"M{t(20)},0 H{t(430)} C{t(360)},30 {t(318)},44 {t(286)},74 L{t(180)},186 L{t(20)},222Z", "INK")
        p.path(f"M{t(20)},214 L{t(180)},184 C{t(196)},220 {t(194)},262 {t(180)},300 H{t(20)}Z", "BLUE"); p.path(f"M{t(20)},300 H{t(240)} V350 H{t(20)}Z", "BAND")
    p.unclip()
    p.path("M240,84 C268,56 300,42 340,34 L286,72 L186,176 H146Z", "GLASS"); p.path("M266,66 L300,46 L176,176 H156Z", "SHINE")
    for m in (0, 1):
        t = (lambda x: end-x) if m else (lambda x: x)
        p.path(f"M{t(180)},184 C{t(196)},220 {t(194)},262 {t(180)},300", w=4)
        p.path(f"M{t(92)},224 L{t(160)},208 L{t(164)},224 L{t(140)},240 L{t(80)},244Z", "INK", 4); p.circ(t(112), 230, 8, "WHITE"); p.circ(t(142), 223, 8, "WHITE")
        p.path(f"M{t(352)},92 H{t(414)} V170 H{t(290)}Z", "GLASS", 6)
        a, b = sorted((t(446), t(524))); p.rect(a, 72, b, 288, "BLUE", 4, 5); p.glass(a+18, 92, b-18, 164, 4, 5)
        for x in (434, 536): p.line(t(x), 184, t(x), 272, 5, "WHITE")
    p.path(B, w=9); p.line(206, 294, 1856, 294, 6)
    for a, b in ((600, 830), (1240, 1460)):                                                               # grilles
        p.rect(a, 72, b, 200, "STEEL", 4, 6)
        for y in range(90, 194, 15): p.line(a+12, y, b-12, y, 4)
    for x in (870, 1200): p.line(x, 50, x, 290, 4)
    for x in (640, 860, 1080, 1300): p.path(f"M{x},18 L{x+10},4 H{x+170} L{x+180},18Z", "STEEL", 6)
    return "".join(p.o)

# ---- Great Western Railway and Heathrow Express ------------------------------------------------------------------
def class165_gwr():
    return networker_turbo(body="FOREST", door="SHINE", band=None, roof="STEEL", skirt="FOREST", detail="WHITE", edge="YELLOW",
                           paint=lambda p: p.rect(262, 232, 2430, 238, "WHITE"))
def class387_gwr():
    return electrostar(body="FOREST", door="SHINE", strip=None, roof="ROOF", detail="WHITE", paint=lambda p: p.rect(252, 240, 2060, 246, "WHITE"))
def class387_hx():
    """Silver, with a very dark purple panel and a white line. There is no purple ink."""
    def paint(p):
        p.path("M330,74 H400 C330,130 330,220 420,275 H350 C250,220 250,130 330,74Z", "WHITE"); p.path("M400,74 H1290 C1370,130 1370,220 1280,275 H420 C330,220 330,130 400,74Z", "MIDNIGHT")
        p.path("M1290,74 H1330 C1412,130 1412,220 1322,275 H1280 C1370,220 1370,130 1290,74Z", "WHITE")
    return electrostar(body="ROOF", door="ROOF", strip=None, roof="STEEL", skirt="ROOF", paint=paint)

# ---- London Northwestern: dark green front and doors, light grey side -----------------------------------------------
def class350(): return desiro_uk(body="ROOF", cab_door="FOREST", door="FOREST", front="FOREST", gangway="YELLOW", roof="STEEL", detail="WHITE", paint=_lnr_cab)
def _lnr_cab(p): p.path("M20,0 H330 L312,300 H20Z", "FOREST")
def class730():
    """The 730/2 has a door in the front, so its shape comes from the Desiro and not from the Aventra."""
    def paint(p):
        _lnr_cab(p); p.path("M770,46 H830 L790,300 H730Z M1240,46 H1290 L1330,300 H1280Z M1476,46 H1520 L1490,300 H1446Z", "LEAF")
    return desiro_uk(body="WHITE", cab_door="FOREST", door="FOREST", front="FOREST", band=None, gangway="INK", roof="STEEL", detail="WHITE", paint=paint)

# ---- small toy trains, 108 x 44 ------------------------------------------------------------------------------------------
def toy(p, body, door, front=None, low=None, nose="YELLOW", line=None, roof=None, win="INK", slope=8, gangway=False, sweep=None, edge=None, one=False):
    """front: colour of the cab. sweep: a line behind it. slope: how much the front leans back. one: a door with one leaf."""
    t = 24+slope; d = f"M87,{Y0} H{t+9} Q{t+2},{Y0} {t},8 L22.5,24 L23,{Y1} H87Z"
    if gangway: p.rect(19, 8, 27, 30, "INK", 1)
    p.clip(d); p.rect(18, 0, 107, Y1, body)
    if low: p.rect(18, 27, 107, Y1, low)
    if front: p.path(f"M18,0 H70 Q68,20 56,{Y1} H18Z", front)
    if sweep: p.path(f"M66,0 H72 Q70,20 58,{Y1} H52 Q64,20 66,0Z", sweep)
    p.rect(18, 0, 107, 6, roof or "BAND")
    if line: p.rect(t+8, 6, 107, 8, line)
    if edge: p.path(f"M18,0 H{t+12} Q{t+5},7 {t+2},14 L30,27 H18Z", edge)
    p.path(f"M18,0 H{t+8} Q{t+2},6 {t},12 L27,21 H18Z", "INK"); p.path("M18,21 H29 L27,28 H18Z", nose)
    p.rect(max(35, t+4), WT, 42, WB, "WHITE" if win == "WHITE" or front in ("MIDNIGHT", "STEEL", "BAND") else "INK", 1)
    if one: p.rect(48, 7, 59, 32, door, 1, 2); p.rect(51, WT, 56, WB, "WHITE")
    else: _door(p, 46, door, 7)
    _window(p, 68, 82, win) if win == "INK" else p.rect(68, WT, 82, WB, "WHITE", 1)
    p.unclip(); p.path(d, w=2)

def toy_68(p):
    d = f"M87,{Y0+2} H50 Q42,5 38,10 L27,22 Q22,25 22,28 V{Y1} H87Z"
    p.clip(d); p.rect(18, 0, 107, Y1, "MIDNIGHT"); p.rect(18, 0, 56, Y1, "BLUE"); p.rect(18, 0, 107, 8, "BAND")
    p.path("M18,0 H52 L31,22 H18Z", "INK"); p.path(f"M18,22 H32 V{Y1} H18Z", "BLUE"); p.unclip(); p.path(d, w=2); p.rect(44, WT, 51, WB, "WHITE", 1)
    for x in (58, 63, 68, 73, 78): p.line(x, 12, x, 21, 2, "SKY")

LINE = ((1.46, 62), (1.18, 88)); LONG = ((1.45, 62), (1.10, 88)); STAR = ((1.50, 62), (1.38, 88), 0, 2112); AVE = ((1.46, 64), (1.16, 90), *AVENTRA_CUT)
TRAINS = {   # folder: (function, title, background, title ink, portrait (scale, x), landscape (scale, x), cut-out x0, x1)
    "class444-swr":         (class444, "Weymouth", "PASTEL", "INK", *LONG, *CUT_LONG),
    "class450-swr":         (class450, "Windsor", "CREAM", "INK", *LINE, *DESIRO_CUT),
    "class158-swr":         (class158, "Exeter", "IVORY", "MIDNIGHT", *LONG, *SPRINTER_CUT),
    "class484-island-line": (class484, "Shanklin", "ORANGE", "INK", (1.50, 62), (1.24, 88), *DTRAIN_CUT),
    "class357-c2c":         (class357, "Southend", "SKY", "WHITE", (1.48, 62), (1.30, 88), 0, 2111),
    "class720-c2c":         (class720_c2c, "Basildon", "NAVY", "WHITE", *AVE),
    "class720-greater-anglia": (class720_ga, "Clacton", "GREEN", "WHITE", *AVE),
    "class745-greater-anglia": (class745, "Norwich", "RED", "WHITE", (1.44, 62), (1.16, 88), *FLIRT_CUT),
    "class755-greater-anglia": (class755, "Lowestoft", "BLUE", "WHITE", (1.44, 62), (0.82, 88), *FLIRT_CUT),
    "class165-chiltern":    (class165_chiltern, "Aylesbury", "LEAF", "INK", *LONG, *NETWORKER_CUT),
    "class168-chiltern":    (class168, "Oxford", "RED", "WHITE", (1.45, 62), (1.08, 90), *TURBO_CUT),
    "class68-chiltern":     (class68, "Birmingham", "CREAM", "INK", (1.40, 72), (1.06, 88), 0, 2062),
    "class165-gwr":         (class165_gwr, "Bristol", "ROOF", "FOREST", *LONG, *NETWORKER_CUT),
    "class387-gwr":         (class387_gwr, "Newbury", "WHITE", "FOREST", *STAR),
    "class387-heathrow-express": (class387_hx, "Heathrow", "NAVY", "WHITE", *STAR),
    "class350-lnr":         (class350, "Northampton", "PASTEL", "INK", *LINE, *DESIRO_CUT),
    "class730-lnr":         (class730, "Milton Keynes", "YELLOW", "INK", *LINE, *DESIRO_CUT),
}
END = (22, 87)
SWR = dict(front="MIDNIGHT", gangway=True, slope=4)
TOYS = {
    "class444-swr":         (lambda p: toy(p, "WHITE", "WHITE", one=True, **SWR), *END),
    "class450-swr":         (lambda p: toy(p, "WHITE", "WHITE", **SWR), *END),
    "class158-swr":         (lambda p: toy(p, "WHITE", "WHITE", **{**SWR, "slope": 7}), *END),
    "class484-island-line": (lambda p: toy(p, "WHITE", "WHITE", front="MIDNIGHT", slope=0, one=True), *END),
    "class357-c2c":         (lambda p: toy(p, "WHITE", "MIDNIGHT", line="ORANGE", roof="WHITE", slope=2), *END),
    "class720-c2c":         (lambda p: toy(p, "WHITE", "ROSE", edge="ROSE"), *END),
    "class720-greater-anglia": (lambda p: toy(p, "WHITE", "RED", edge="RED"), *END),
    "class745-greater-anglia": (lambda p: toy(p, "WHITE", "RED", edge="RED", slope=12), *END),
    "class755-greater-anglia": (lambda p: toy(p, "WHITE", "RED", edge="RED", slope=12, low="STEEL"), *END),
    "class165-chiltern":    (lambda p: toy(p, "WHITE", "WHITE", line="BLUE", low=None, slope=5, sweep="BLUE"), *END),
    "class168-chiltern":    (lambda p: toy(p, "WHITE", "WHITE", line="BLUE", slope=9), *END),
    "class68-chiltern":     (toy_68, *END),
    "class165-gwr":         (lambda p: toy(p, "GREEN", "WHITE", win="WHITE", slope=5), *END),
    "class387-gwr":         (lambda p: toy(p, "GREEN", "WHITE", line="WHITE", win="WHITE", slope=2, gangway=True), *END),
    "class387-heathrow-express": (lambda p: toy(p, "WHITE", "BLUE", sweep="MIDNIGHT", slope=2, gangway=True), *END),
    "class350-lnr":         (lambda p: toy(p, "WHITE", "GREEN", front="GREEN", nose="GREEN", slope=4, gangway=True), *END),
    "class730-lnr":         (lambda p: toy(p, "WHITE", "GREEN", front="GREEN", nose="GREEN", sweep="LEAF", slope=4, gangway=True), *END),
}
