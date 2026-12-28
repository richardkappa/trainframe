"""London Underground trains: 1973, 1992, 1995/1996, 2009 and S Stock. Owner: batch 3-underground.

1 unit = 1 cm, rail top at y = 384, nose at about x = 64. The positions of doors, windows and wheels are
the real ones, from the sizes in the information sheets of London Underground (batches/3-underground/notes.md).
The cab is a little longer than the real one, so that its colours are clear.
"""
import trains as T
from trainart import Pen

RAIL = 384

def _wheels(p, c, half, r):
    """A low bogie: small wheels and a plain frame. c: centre, half: half of the wheelbase."""
    a, b = c-half, c+half
    for x in (a, b): p.circ(x, RAIL-r, r, "INK"); p.circ(x, RAIL-r, r-12, "STEEL"); p.circ(x, RAIL-r, 10, "SHINE", 4)
    p.path(f"M{a-40:g},318 H{b+40:g} L{b+20:g},342 H{a-20:g}Z", "STEEL", 6)
    p.line(c-34, 330, c+34, 330, 4)

def _box(p, a, b, y, kind):
    """A flat equipment box below the floor. The boxes of Pen.box are too tall for a Tube train."""
    p.rect(a, 314, b, y, "STEEL", 4, 6)
    if kind == "louvre":
        for x in range(int(a)+16, int(b)-8, 14): p.line(x, 328, x, y-9, 4)
    elif kind == "panels":
        n = round((b-a)/90)
        for i in range(1, n): p.line(a+(b-a)*i/n, 318, a+(b-a)*i/n, y-2, 4)
        for i in range(n): x = a+(b-a)*(i+.5)/n; p.line(x-13, 336, x+13, 336, 5)
    else: p.rect(a+14, 330, b-14, y-9, "INK", 3)

def _leaf(p, x, w, y0, glass, ink, y1=316, r=10):
    """One door leaf. glass: (left, right, top, bottom), left and right from the edge of the leaf."""
    p.rect(x, y0, x+w, y1, ink, 0, 6); a, b, t, u = glass
    p.glass(x+a, t, x+b, u, r, 6)

def _sides(p, dx, look, doors, windows):
    """doors: (left, width, 1 or 2 leaves). windows: (left, right)."""
    y0, (t, u), gw = look["door"], look["door_glass"], look["glass_width"]
    for x, w, n in doors:
        q = w/n
        for i in range(n):
            a = (q-gw)/2+(look.get("inwards", 0)*(1 if i == 0 else -1) if n == 2 else 0)
            _leaf(p, dx+x+i*q, q, y0, (a, a+gw, t, u), look["door_ink"])
        if n == 2 and look.get("yellow"): p.line(dx+x+q, y0+10, dx+x+q, 306, 2.5, "SHINE")
    t, u = look["window"]
    for a, b in windows:
        p.glass(dx+a, t, dx+b, u, look.get("round", 10), 6)
        if look.get("vent"): p.rect(dx+a+6, t-20, dx+b-6, t-11, "INK", 3)

def _livery(p, x0, x1, skirt, roof, white="WHITE"):
    p.rect(x0, 80, x1, 340, white); p.rect(x0, 80, x1, roof, "ROOF"); p.rect(x0, skirt, x1, 340, "BLUE")

def tube(body, cab, look, length, doors, windows, bogies, half, r, boxes, after):
    """A small train for the deep tunnels. body: outline of the first car. cab(p, part): paints the front.
    after: (doors, windows) of the start of the next car, from its own end."""
    p = Pen(); p.rail(); p.path(f"M84,306 H{length} V334 H84Z", "INK")
    for a, b, y, kind in boxes: _box(p, a, b, y, kind)
    for c in bogies: _wheels(p, c, half, r)
    p.rect(30, 324, 78, 346, "STEEL", 4, 6); p.line(44, 326, 44, 344, 4)
    p.path(body, look.get("white", "WHITE"), 12); p.clip(body)
    _livery(p, look["cab_end"], length+10, look["skirt"], look["roof"], look.get("white", "WHITE"))
    cab(p, 0); p.unclip(); p.path(body, w=9)
    p.line(look["cab_end"], look["roof"], length, look["roof"], 4)
    cab(p, 1); _sides(p, 0, look, doors, windows)
    p.line(look["cab_end"], 318, length, 318, 6)
    p.rect(length, 176, length+36, 312, "STEEL", 0, 6); p.line(length+18, 180, length+18, 308, 4)
    if T.FOLLOW:
        x = length+36; p.path(f"M{x},306 H{x+1200} V334 H{x}Z", "INK"); _wheels(p, x+310, half, r)
        b = f"M{x},322 V134 Q{x+4},98 {x+40},96 H{x+1200} V322Z"
        p.path(b, look.get("white", "WHITE"), 12); p.clip(b)
        _livery(p, x, x+1210, look["skirt"], look["roof"], look.get("white", "WHITE")); p.unclip(); p.path(b, w=9)
        p.line(x+6, look["roof"], x+1200, look["roof"], 4); _sides(p, x, look, *after); p.line(x, 318, x+1200, 318, 6)
    return "".join(p.o)

def _lamp(p, x, y, r=9, ink="YELLOW"): p.circ(x, y, r, ink, 4)

# ---- 1973 Stock: Piccadilly line ---------------------------------------------------
B1973 = "M1810,96 H146 C108,96 90,108 84,138 L66,252 V322 H1810Z"
def stock1973():
    def cab(p, part):
        if not part:
            p.path("M40,80 H142 V330 H40Z", "RED"); p.path("M40,148 H142 V244 H40Z", "STEEL")      # red, a grey band, red
        else:
            p.path("M80,146 H112 Q118,146 118,152 V214 Q118,220 112,220 H69Z", "INK", 4)            # the curved end of the front window
            p.path("M94,152 h12 l-12,62 h-12Z", "GLASS")
            _lamp(p, 80, 272); _lamp(p, 108, 112, 8, "WHITE"); p.line(142, 99, 142, 318, 5)
            p.path("M160,318 V146 Q160,116 184,116 H204 Q228,116 228,146 V318", w=5)               # white door of the driver
            p.glass(175, 134, 213, 236, 12, 6)
    look = dict(cab_end=142, skirt=264, roof=122, door=116, door_glass=(136, 236), glass_width=42, inwards=4, door_ink="RED", window=(162, 238), vent=True)
    return tube(B1973, cab, look, 1810,
                [(562, 146, 2), (1130, 146, 2), (1662, 76, 1)],
                [(246, 386), (404, 536), (798, 904), (926, 1034), (1310, 1462), (1490, 1638)],
                (376, 1488), 95, 39, ((560, 700, 356, "louvre"), (716, 930, 354, "panels"), (946, 1080, 358, "vent"), (1096, 1230, 356, "louvre")),
                ([(20, 76, 1), (560, 146, 2)], [(118, 262), (282, 430), (796, 902), (924, 1032)]))

# ---- 1992 Stock: Central line, and Waterloo and City line ----------------------------
B1992 = "M1704,96 H142 C104,96 88,106 82,136 L66,236 V322 H1704Z"
def stock1992(front="RED"):
    """front: colour of the panels around the front windows. Red is the new Central line front."""
    def cab(p, part):
        if not part:
            p.path("M40,80 H152 V330 H40Z", "RED"); p.path("M40,303 H152 V330 H40Z", "BAND")
            if front != "RED":                                                  # dark panels to the edge, red below the lamps
                p.path("M40,80 H132 Q114,104 113,140 L104,240 V284 H40Z", front)
            p.rect(50, 250, 98, 280, "BAND" if front == "RED" else "INK", 4, 4)
        else:
            p.path("M81,140 H100 Q108,140 107,150 L99,226 Q98,236 88,236 H66Z", "INK", 4); p.path("M87,148 h10 l-10,78 h-12Z", "GLASS")
            _lamp(p, 84, 265, 8)
            p.glass(116, 162, 142, 226, 8, 6); p.line(152, 99, 152, 318, 5)
            p.line(178, 126, 178, 316, 4); p.line(286, 126, 286, 316, 4); p.glass(194, 160, 252, 238, 12, 6)
    look = dict(cab_end=152, skirt=268, roof=116, door=108, door_glass=(134, 238), glass_width=62, inwards=8, door_ink="RED", window=(132, 230), round=12, yellow=True)
    return tube(B1992, cab, look, 1704,
                [(533, 254, 2), (994, 258, 2), (1519, 127, 1)],
                [(302, 516), (806, 974), (1272, 1500)],
                (395, 1395), 95, 35, ((560, 690, 352, "louvre"), (706, 900, 356, "panels"), (916, 1060, 352, "louvre"), (1076, 1230, 356, "panels")),
                ([(56, 127, 1), (450, 256, 2), (912, 256, 2)], [(202, 432), (726, 892)]))

# ---- 1995 Stock (Northern line) and 1996 Stock (Jubilee line): the same body -----------
B1995 = "M1857,96 H156 C118,96 102,106 96,134 L68,238 V322 H1857Z"
def stock1995(boxes="1995"):
    def cab(p, part):
        if not part:
            p.path("M40,80 H168 V330 H40Z", "RED")
            p.path("M40,80 H146 Q126,104 122,140 L110,228 L40,268Z", "BAND"); p.path("M40,304 H168 V330 H40Z", "BAND")
            p.rect(50, 266, 98, 290, "INK", 8, 4)
        else:
            p.path("M95,142 H104 Q111,142 110,150 L100,220 Q98,230 88,230 L73,222Z", "INK", 4); p.path("M97,150 h8 l-10,70 h-12Z", "GLASS")
            _lamp(p, 84, 278, 7)
            p.path("M132,172 H146 Q152,172 152,178 V222 Q152,228 146,228 H130 Q123,228 124,220Z", "GLASS", 6)
            p.rect(136, 262, 146, 288, "INK", 2); p.line(168, 99, 168, 318, 5); p.line(294, 122, 294, 316, 4)
            p.glass(188, 134, 236, 230, 10, 6)
    look = dict(cab_end=168, skirt=266, roof=118, door=108, door_glass=(134, 230), glass_width=54, inwards=6, door_ink="RED", window=(170, 232), round=12, yellow=True)
    under = {"1995": ((720, 1060, 356, "panels"),), "1996": ((690, 830, 352, "louvre"), (846, 960, 358, "vent"), (976, 1090, 352, "louvre"))}[boxes]
    return tube(B1995, cab, look, 1857,
                [(560, 250, 2), (1118, 248, 2), (1674, 123, 1)],
                [(306, 412), (430, 544), (826, 952), (972, 1102), (1382, 1510), (1530, 1658)],
                (407, 1518), 102, 38, under,
                ([(56, 123, 1), (486, 250, 2)], [(196, 326), (344, 470), (752, 878), (898, 1026)]))

# ---- 2009 Stock: Victoria line -------------------------------------------------------
B2009 = "M1742,96 H140 C104,96 90,108 84,136 Q66,190 66,244 V336 Q66,354 84,354 H150 L160,322 H1742Z"
def stock2009():
    def cab(p, part):
        if not part:
            p.path("M40,80 H158 V360 H40Z", "RED"); p.path("M40,130 H104 Q110,130 109,138 L104,236 Q102,300 78,308 H40Z", "BAND")
        else:
            p.path("M83,140 H98 L93,226 H67Z", "GLASS"); p.path("M90,140 h8 l-5,86 h-10Z", "SHINE"); p.path("M66,234 H96 V256 H66Z", "INK")
            _lamp(p, 82, 246, 9, "WHITE"); _lamp(p, 80, 286, 6)
            p.line(158, 99, 158, 320, 5); p.line(300, 122, 300, 316, 4); p.glass(176, 138, 232, 238, 14, 6)
    look = dict(cab_end=158, skirt=262, roof=116, door=108, door_glass=(138, 238), glass_width=58, inwards=8, door_ink="RED", window=(174, 228), round=8, yellow=True)
    return tube(B2009, cab, look, 1742,
                [(544, 254, 2), (1046, 255, 2), (1548, 130, 1)],
                [(324, 520), (822, 1022), (1325, 1524)],
                (419, 1428), 95, 36, ((566, 760, 350, "panels"), (776, 920, 350, "louvre"), (936, 1130, 350, "panels"), (1146, 1280, 350, "louvre")),
                ([(56, 130, 1), (462, 254, 2)], [(210, 438), (740, 942)]))

# ---- S Stock: Metropolitan, District, Circle, Hammersmith and City lines ---------------
BS = "M1826,16 H190 C132,16 104,30 94,66 Q66,150 64,232 V300 Q64,330 88,332 H152 L166,298 H1826Z"
def s_stock():
    p = Pen(); p.rail(); p.path("M160,280 H1826 V306 H160Z", "INK")
    p.box(664, 810, 350, "panels", 284); p.box(826, 904, 346, "vent", 284); p.box(920, 1118, 350, "panels", 284); p.box(1134, 1270, 350, "louvre", 284)
    p.bogie(331, 539, 40); p.bogie(1414, 1622, 40); p.coupler()
    p.path(BS, "WHITE", 12); p.clip(BS)
    p.rect(168, 0, 1840, 50, "ROOF"); p.rect(168, 242, 1840, 310, "BLUE")
    p.path("M40,0 H168 V340 H40Z", "RED"); p.path("M40,312 H176 V340 H40Z", "STEEL")
    p.path("M40,54 H104 Q120,56 119,74 L113,206 Q110,258 80,264 H40Z", "BAND")
    p.unclip(); p.path(BS, w=9)
    p.path("M99,64 H106 Q112,66 111,76 L104,196 H67 Q72,130 99,64Z", "GLASS"); p.path("M102,72 h8 l-8,122 h-14Z", "SHINE")
    p.circ(82, 226, 11, "WHITE", 4); p.circ(80, 292, 8, "YELLOW", 4); p.rect(134, 214, 146, 238, "INK", 2)
    p.line(168, 20, 168, 296, 5); p.line(168, 50, 1826, 50, 4); p.line(168, 80, 1826, 80, 4)
    def door(x, w, g, a):
        q = w/2
        for i in (0, 1):
            p.rect(x+i*q, 72, x+q+i*q, 286, "RED", 0, 6); s = x+(a if i == 0 else w-a-g); p.glass(s, 98, s+g, 204, 12, 6)
    p.line(272, 82, 272, 292, 4); p.glass(188, 96, 242, 204, 14, 6)
    door(456, 154, 40, 20)
    for x in (958, 1500): door(x, 193, 57, 23)
    for a, b in ((312, 436), (630, 768), (800, 938), (1171, 1309), (1343, 1481), (1711, 1774)): p.glass(a, 108, b, 200, 12, 6)
    p.rect(1240, 56, 1384, 78, "INK", 3)
    for i, w in enumerate((12, 18, 9, 15, 12)): p.rect(1270+i*20, 64, 1270+i*20+w, 70, "YELLOW")
    p.line(168, 290, 1826, 290, 6)
    for a, b in ((330, 530), (830, 1284)): p.path(f"M{a},12 L{a+10},2 H{b-10} L{b},12Z", "STEEL", 6)
    p.bellows(1826, 78, 40, 292)
    if T.FOLLOW:
        x = 1904; p.path(f"M{x},280 H{x+1000} V306 H{x}Z", "INK"); p.bogie(x+175, x+383, 40)
        p.rect(x, 16, x+1000, 296, "WHITE", 0, 9); p.rect(x+5, 21, x+1000, 50, "ROOF"); p.rect(x+5, 242, x+1000, 291, "BLUE")
        p.line(x, 50, x+1000, 50, 4); p.line(x, 80, x+1000, 80, 4)
        for q in (148, 690): door(x+q, 193, 57, 23)
        for a, b in ((52, 126), (361, 499), (533, 671)): p.glass(x+a, 108, x+b, 200, 12, 6)
        p.line(x, 290, x+1000, 290, 6)
    return "".join(p.o)
