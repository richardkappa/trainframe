"""Batch 14: engines that pull special trains in 2027, and that had no drawing.

Drawn from the sizes in the sources and from looking at photos (see notes.md). The parts are from batch 9.
"""
import importlib.util, os

import more_trains as M
import trains as T
from more_trains import _curve, _frame, _panto, chimney, coach, wheel
from trainart import Pen

def _parts(batch):
    """The drawing functions of a different batch."""
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), batch, "drawings.py")
    spec = importlib.util.spec_from_file_location("parts_"+batch.replace("-", "_"), path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
H, F4 = _parts("9-heritage"), _parts("4-fast")


# ---- tank engines -----------------------------------------------------------------
def ivatt():
    """A small tank engine with a tall thin chimney and long water tanks."""
    p = Pen(); p.rail(-30, 5200); f, ln = "BAND", "RED"; W, r = (396, 602, 808), 76
    p.path("M36,246 H1140 V302 H36Z", "INK", 6)
    H.smokebox(p, 118, 300, 36, 222); H.boiler(p, 296, 720, 40, 214, f, ln, (306,))
    chimney(p, 214, 66, -28, 36); H.dome(p, 392, 84, 42, 44, f); H.dome(p, 540, 92, 42, 64, f); H.valves(p, 668, 42)
    p.path("M96,244 L150,206 H330 V222 H160 L106,258 H34 V244Z", "BAND", 6)
    for x in (128, 1040): wheel(p, x, 46, "SHINE", 9)
    H.drivers(p, W, r, "SHINE", 13)
    p.path("M352,232 V88 H800 V232Z", f, 9); _frame(p, 374, 108, 780, 214, ln, 5, 12)                    # long side tank
    p.circ(577, 160, 21, "YELLOW", 4); p.circ(577, 160, 11, "RED", 3)                                    # a plain badge, not the real crest
    p.rect(330, 228, 1140, 244, "BAND", 3, 6)
    M.motion(p, (180, 292), W, r, f, ln)
    H.tank_cab(p, 800, 964, 2, 236, f, ln, over=12, door=(880, 944), win=False); p.glass(816, 44, 866, 106, 5, 6)
    p.path("M950,236 V70 L974,56 H1130 V236Z", f, 9); _frame(p, 972, 96, 1112, 216, ln, 5, 10); p.text(1042, 172, "41312", 44, "WHITE")
    H.coal(p, 986, 1120, 58, 28)
    H.buffer(p); H.lamp(p, 208); H.rear(p, 1140); H.steps(p, 892)
    if T.FOLLOW: coach(p, 1230, "GREEN", "GREEN")
    return "".join(p.o)

def prairie():
    """Great Western: a copper ring on the chimney and a brass cover on the boiler."""
    p = Pen(); p.rail(-30, 5200); f = "GREEN"; W, r = (384, 597, 833), 86
    p.path("M36,246 H1210 V302 H36Z", "INK", 6)
    p.path("M330,42 L600,20 H890 V222 H330Z", f, 9); H.smokebox(p, 150, 336, 38, 216)
    chimney(p, 246, 80, -22, 38); p.rect(198, -30, 294, -16, "ORANGE", 5, 6); H.bonnet(p, 560, 26, 40)
    for x, q in ((118, 48), (1086, 54)): wheel(p, x, q, "BAND", 10)
    H.drivers(p, W, r, "BAND", 14)
    p.path("M96,240 L146,206 H330 V222 H160 L108,254 H34 V240Z", "BAND", 6)
    p.path("M480,226 V84 H900 V226Z", f, 9); p.rect(330, 222, 1210, 238, "BAND", 3, 6)
    H.cylinder(p, 166, 290, 292, W[1], r, f, None, 36); H.coupling(p, W, r)
    p.path("M890,238 V26 Q892,2 916,0 H1064 V238Z", f, 9); p.path("M880,14 Q888,-14 916,-16 H1080 L1074,10 H912Z", "INK", 5)
    p.glass(908, 44, 960, 104, 5, 6); p.path("M984,238 V62 Q986,38 1008,38 H1064 V238Z", "INK", 6)
    p.path("M1046,238 V74 H1172 Q1200,76 1200,104 V238Z", f, 9); H.plate(p, 1070, 126, 1180, 176, "4144", "BAND", "YELLOW", 38); H.coal(p, 1070, 1180, 72, 28)
    H.buffer(p); H.lamp(p, 210); H.rear(p, 1210); H.steps(p, 996)
    if T.FOLLOW: coach(p, 1300, "UMBER", "IVORY")
    return "".join(p.o)


# ---- engines with a tender ----------------------------------------------------------
def nine_f():
    """Ten big wheels close together, and a high plate with air below it."""
    p = Pen(); p.rail(-30, 5200); f = "BAND"; W, r = (372, 537, 702, 867, 1032), 76
    p.path("M36,252 H1180 V304 H36Z", "INK", 6)
    p.path("M390,14 L760,-4 H1050 V178 H390Z", f, 9); H.smokebox(p, 186, 396, 10, 186)
    for x in (402, 560, 720, 880): p.line(x, 20 if x < 500 else 6, x, 172, 5, "INK")
    chimney(p, 292, 88, -26, 10); H.dome(p, 640, 100, 6, 30, f); H.valves(p, 960, -4); p.line(410, 58, 1040, 44, 5, "SHINE")
    p.path("M860,176 H1080 V262 H930Z", f, 8)                                                             # firebox above the wheels
    wheel(p, 116, 46, "SHINE", 9); H.drivers(p, W, r, "SHINE", 12)
    p.path("M34,240 H96 L176,166 H1180 V184 H186 L108,256 H34Z", "BAND", 6)
    M.motion(p, (176, 298), (W[0], W[2], W[1], W[3], W[4]), r, f, "SHINE")
    p.path("M150,168 V58 Q152,34 184,32 H344 V168Z", "STEEL", 8); p.line(200, 122, 290, 122, 7)   # smoke plate
    H.buffer(p); H.lamp(p, 208)
    H.cab(p, 1050, 1176, -14, 240, f, None, "92134", "WHITE", 40); H.steps(p, 1130)
    H.tender(p, 1226, 1970, f, None, "SHINE", None, r=48, top=46)
    if T.FOLLOW: coach(p, 2040, "RED", "IVORY")
    return "".join(p.o)

def castle():
    """A long green express engine with a name above its middle wheel."""
    p = Pen(); p.rail(-30, 5200); f, ln = "GREEN", "ORANGE"; lead, drv, r = (128, 342), (560, 800, 1037), 102
    p.path("M36,246 H190 L236,206 H1230 V262 H1130 L1090,304 H84 L36,300Z", "INK", 6)
    p.path("M400,26 L800,8 V210 H400Z", f, 9); p.path("M800,2 H1080 V236 H870 L830,200 H800Z", f, 9); H.smokebox(p, 186, 406, 22, 204)
    for x in (412, 560, 700, 812): p.line(x, 32 if x < 500 else 16, x, 200, 5, ln)
    chimney(p, 292, 92, -24, 22); p.rect(238, -32, 346, -16, "ORANGE", 5, 6); H.bonnet(p, 690, 14, 40)
    H.footplate(p, 0, 1230, 202, "BAND", 16, (170, 238)); H.splash(p, drv, r, 204, f, "YELLOW")
    for x in lead: wheel(p, x, 48, "BAND", 10)
    H.drivers(p, drv, r, "BAND", 16); H.cylinder(p, 208, 330, 288, drv[1], r, f, ln, 36); H.coupling(p, drv, r, 11)
    p.path("M120,238 Q196,238 214,190 Q222,168 250,168", "none", 13)                                      # steam pipe to the outside cylinder
    H.arc_name(p, 800, r, "BAND"); H.buffer(p); H.lamp(p, 212)
    H.cab(p, 1070, 1220, -8, 240, f, ln, "7029", "YELLOW", 44, wins="one", open_=True); H.steps(p, 1176)
    H.tender(p, 1270, 1960, f, ln, "BAND", None, r=64, top=44)
    p.circ(1615, 158, 26, "YELLOW", 5); p.circ(1615, 158, 14, "RED", 3)
    if T.FOLLOW: coach(p, 2030, "UMBER", "IVORY")
    return "".join(p.o)

def light_pacific(number, name, plate_ink, badge):
    """A rebuilt Bulleid engine. The shape is almost the same as Clan Line, with a different name and coaches."""
    follow, T.FOLLOW = T.FOLLOW, False
    try: s = T.clan_line()
    finally: T.FOLLOW = follow
    a = s.index('<rect x="612" y="119"'); b = s.index('<path d="M172,205', a)                             # its name plate
    p = Pen(); p.rect(586, 112, 822, 142, plate_ink, 3, 6); p.text(704, 134, name, 17 if len(name) > 12 else 21, "WHITE")
    p.path("M672,46 H736 V82 Q732,100 704,108 Q676,100 672,82Z" if badge == "shield" else "M704,42 a30,34 0 1 0 .1,0Z", "YELLOW", 5)
    p.circ(704, 74, 15, "RED", 3)
    s = (s[:a]+"".join(p.o)+s[b:]).replace(">35028<", f">{number}<")
    q = Pen()
    if T.FOLLOW: coach(q, 2220, "GREEN", "GREEN")
    return s+"".join(q.o)
def sinclair(): return light_pacific("34059", "SIR ARCHIBALD SINCLAIR", "BLUE", "oval")
def eddystone(): return light_pacific("34028", "EDDYSTONE", "RED", "shield")


# ---- electric and diesel ---------------------------------------------------------------
def _ends(p, end, beam="RED"):
    for s, x in ((1, 0), (-1, end)):
        a, b = sorted((x+s*28, x+s*62)); p.rect(a, 262, b, 304, beam, 3, 6)
        a, b = sorted((x+s*8, x+s*28)); p.rect(a, 276, b, 290, "STEEL", 2, 5); a, b = sorted((x, x+s*10)); p.rect(a, 260, b, 306, "ROOF", 4, 5)
def _slats(p, x0, y0, x1, y1, f):
    p.rect(x0, y0, x1, y1, f, 4, 6)
    for x in range(int(x0)+13, int(x1)-6, 13): p.line(x, y0+9, x, y1-9, 3)
def _grey_coach(p, x):
    if T.FOLLOW: p.link(x-90, x-30, 290); coach(p, x, "RED", "IVORY")

def _blue_coach(p, x):
    """The coaches of the blue electric years."""
    if T.FOLLOW: p.link(x-90, x-30, 290); coach(p, x, "BLUE", "PALE")

def class86():
    """A blue electric engine with a white cab top, a yellow panel on the nose and one arm on the roof."""
    p = Pen(); p.rail(-30, 5200); end = 1783
    B = f"M112,18 H{end-112} Q{end-84},20 {end-78},44 L{end-46},164 V286 H46 V164 L78,44 Q84,20 112,18Z"
    p.path(f"M90,286 H{end-90} V312 H90Z", "INK"); p.box(700, 860, 352, "panels"); p.box(890, 1080, 346, "vent")
    p.bogie(296, 624, 57); p.bogie(end-624, end-296, 57); _ends(p, end)
    p.path(B, "BLUE", 12); p.clip(B); p.rect(0, 0, end, 50, "ROOF")
    for m in (0, 1):
        t = (lambda x: end-x) if m else (lambda x: x)
        p.path(f"M{t(30)},0 H{t(290)} V166 H{t(30)}Z", "WHITE"); p.path(f"M{t(30)},172 H{t(84)} V248 H{t(30)}Z", "YELLOW"); p.path(f"M{t(30)},262 H{t(100)} V300 H{t(30)}Z", "RED")
    p.line(290, 50, end-290, 50, 5, "ORANGE"); p.unclip(); p.path(B, w=9)
    p.path("M84,60 H100 V152 H60Z", "GLASS", 5); p.path(f"M{end-84},60 H{end-100} V152 H{end-60}Z", "GLASS", 5); p.circ(58, 222, 9, "WHITE", 4)
    for m in (0, 1):
        t = (lambda x: end-x) if m else (lambda x: x); q = lambda a, b: sorted((t(a), t(b)))
        for u, v in ((122, 184), (194, 270)): a, b = q(u, v); p.glass(a, 62, b, 152, 6, 6)
        a, b = q(304, 382); p.rect(a, 56, b, 284, "BLUE", 5, 5); a, b = q(322, 364); p.glass(a, 72, b, 148, 4, 5)
        for x in (296, 390): p.line(t(x), 176, t(x), 272, 5, "ROOF")
    for x in (430, 520): _slats(p, x, 74, x+80, 142, "NAVY")
    for x in (650, 760): p.glass(x, 78, x+74, 138, 5, 6)
    for x in range(880, 1280, 90): _slats(p, x, 74, x+78, 142, "NAVY")
    H.plate(p, 660, 170, 830, 204, None, "RED", "WHITE", edge=None); p.line(684, 187, 806, 187, 6, "WHITE")
    p.line(60, 286, end-60, 286, 6); p.path(f"M560,18 L574,4 H1180 L1194,18Z", "STEEL", 6); _panto(p, 720, 4)
    for x in (930, 990, 1050, 1110): p.rect(x, -14, x+22, 6, "PALE", 4, 4)
    _blue_coach(p, end+70); return "".join(p.o)

def deltic():
    """A big diesel engine with a long nose at each end, in two greens."""
    p = Pen(); p.rail(-30, 5200); end = 2118
    B = (f"M344,12 H{end-344} Q{end-316},14 {end-302},38 L{end-268},112 Q{end-120},110 {end-82},122 Q{end-52},134 {end-48},176 V276 Q{end-50},296 {end-72},296 "
         "H72 Q50,296 48,276 V176 Q52,134 82,122 Q120,110 268,112 L302,38 Q316,14 344,12Z")
    p.path(f"M90,292 H{end-90} V314 H90Z", "INK"); p.box(880, 1238, 356, "panels")
    for a in (270, end-690): F4._bogie3(p, a, a+420, 57)
    _ends(p, end)
    p.path(B, "FOREST", 12); p.clip(B); p.rect(0, 0, end, 40, "ROOF"); p.path(f"M20,228 H{end-20} V300 H20Z", "LEAF")
    for m in (0, 1):
        t = (lambda x: end-x) if m else (lambda x: x)
        p.path(f"M{t(262)},116 L{t(300)},30 H{t(452)} V116Z", "WHITE")                                      # the windows have a white frame
    p.unclip(); p.path(B, w=9); p.line(52, 228, end-52, 228, 4)
    p.path("M286,104 L308,46 H330 V104Z", "GLASS", 5); p.path(f"M{end-286},104 L{end-308},46 H{end-330} V104Z", "GLASS", 5)
    p.path("M50,148 h12 v32 h-14Z", "WHITE", 4); p.circ(58, 206, 9, "WHITE", 4)
    for m in (0, 1):
        t = (lambda x: end-x) if m else (lambda x: x); q = lambda a, b: sorted((t(a), t(b)))
        a, b = q(346, 436); p.glass(a, 46, b, 104, 5, 6); a, b = q(466, 544); p.rect(a, 48, b, 288, "FOREST", 5, 5); a, b = q(482, 528); p.glass(a, 64, b, 120, 4, 5)
        for x in (458, 552): p.line(t(x), 150, t(x), 272, 5, "ROOF")
        a, b = q(120, 238); _slats(p, a, 134, b, 214, "STEEL")
    for x in (610, 1330): _slats(p, x, 52, x+178, 108, "STEEL")
    for x in (840, 1000, 1160): p.glass(x, 60, x+118, 108, 6, 6)
    H.plate(p, 900, 146, 1218, 192, "TULYAR", "RED", "WHITE", 32, "YELLOW"); p.text(690, 194, "D9015", 38, "WHITE")
    p.line(70, 296, end-70, 296, 6)
    for x in (640, 1200): p.path(f"M{x},12 L{x+14},-4 H{x+250} L{x+264},12Z", "STEEL", 6); p.circ(x+132, 4, 7, "INK")
    _grey_coach(p, end+70); return "".join(p.o)

# folder: (function, title, background ink, title ink, portrait (scale, x), landscape (scale, x), cut-out x0, x1)
P = (1.32, 84)
TRAINS = {
    "watercress-41312":     (ivatt,     "Ivatt tank",  "YELLOW", "INK", P, (1.10, 90), -14, 1194),
    "didcot-4144":          (prairie,   "Didcot",      "CREAM",  "INK", P, (1.10, 90), -14, 1264),
    "great-central-92134":  (nine_f,    "Loughborough", "YELLOW", "INK", P, (0.86, 70), -14, 2010),
    "clun-castle":          (castle,    "Clun Castle", "IVORY",  "INK", P, (0.86, 70), -14, 2000),
    "bluebell-sinclair":    (sinclair,  "Sinclair",    "CREAM",  "INK", P, (0.80, 70), -14, 2180),
    "swanage-eddystone":    (eddystone, "Eddystone",   "YELLOW", "INK", P, (0.80, 70), -14, 2180),
    "class86-electric":     (class86,   "Class 86",    "CREAM",  "INK", P, (0.92, 80), -14, 1797),
    "deltic-tulyar":        (deltic,    "Tulyar",      "YELLOW", "INK", P, (0.80, 70), -14, 2132),
}
TOYS = {}                       # these trains are never in the departure list
STRIPS = tuple(TRAINS)
