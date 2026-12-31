"""Batch 9: engines of the steam railways of Great Britain and Northern Ireland.

These trains are never in a timetable. The shapes are drawn from the sizes in the sources and from looking at
photos (see notes.md). Narrow gauge engines are drawn about two times larger than the others, as River Irt is.
"""
import more_trains as M
import trains as T
from more_trains import _curve, _frame, chimney, coach, old_coach, rod, wheel, weight
from trainart import Pen

# ---- parts ------------------------------------------------------------------------
def buffer(p, y=280, x=28):
    p.rect(x, y-19, x+32, y+19, "RED", 2, 6); p.rect(x-20, y-7, x, y+7, "STEEL", 2, 5); p.rect(x-32, y-22, x-20, y+22, "ROOF", 4, 6)
def rear(p, x, y=280, beam="RED"):
    p.rect(x, y-19, x+12, y+19, beam, 2, 5); p.rect(x+12, y-7, x+28, y+7, "STEEL", 2, 5); p.rect(x+28, y-22, x+40, y+22, "ROOF", 4, 6)
def lamp(p, y, x=64): p.circ(x, y, 14, "WHITE", 6); p.line(x, y+14, x, y+26, 6)
def dome(p, x, w, y, h, f, top=None):
    a = w/2; p.path(f"M{x-a:g},{y} V{y-h*.45:g} Q{x-a:g},{y-h} {x},{y-h} Q{x+a:g},{y-h} {x+a:g},{y-h*.45:g} V{y}Z", f, 7)
    if top: p.rect(x-7, y-h-16, x+7, y-h+2, top, 3, 5)
def bonnet(p, x, y, h=44, f="YELLOW"):
    """Brass cover of the safety valves of the Great Western engines."""
    p.path(f"M{x-22},{y} Q{x-15},{y-8} {x-14},{y-h} H{x+14} Q{x+15},{y-8} {x+22},{y}Z", f, 6)
def valves(p, x, y, f="YELLOW"):
    for q in (x-12, x+12): p.rect(q-6, y-20, q+6, y, f, 2, 4)
def coal(p, x0, x1, y, h=36):
    w = x1-x0; p.path(f"M{x0},{y} L{x0+w*.14:.0f},{y-h*.7:.0f} L{x0+w*.36:.0f},{y-h} L{x0+w*.56:.0f},{y-h*.72:.0f} L{x0+w*.8:.0f},{y-h*.95:.0f} L{x1},{y}Z", "INK", 5)
    for q in (.27, .47, .7): p.path(f"M{x0+w*q:.0f},{y-h*.55:.0f} l12,-6 l8,8 l-10,7Z", "SHINE")
def smokebox(p, x0, x1, y0, y1, f="INK"):
    p.rect(x0, y0, x1, y1, f, 8, 9); m = (y1-y0)*.18
    p.path(f"M{x0},{y0+m:.0f} Q{x0-18},{(y0+y1)/2:.0f} {x0},{y1-m:.0f}Z", "BAND", 6)
def boiler(p, x0, x1, y0, y1, f, ln, bands=(), rail=None, y0b=None):
    b = y0 if y0b is None else y0b
    p.path(f"M{x0},{y0} L{x1},{b} V{y1} H{x0}Z", f, 9)
    for x in bands: p.line(x, y0+(b-y0)*(x-x0)/(x1-x0)+5, x, y1-5, 5, ln)
    if rail: p.line(x0+20, y0+48, x1-6, b+48, 5, rail)
def drivers(p, xs, r, f, spokes=0, tyre="ROOF", bal=True):
    for x in xs:
        wheel(p, x, r, f, spokes, tyre)
        if bal: weight(p, x, r, f)
def splash(p, xs, r, y, f, ln=None):
    a = r+9
    for x in xs:
        h = 384-r-y; q = (max(0, a*a-h*h))**.5
        p.path(f"M{x-q:.0f},{y} A{a},{a} 0 0 1 {x+q:.0f},{y}Z", f, 7)
        if ln: q2 = max(1, (max(0, (a-15)**2-h*h))**.5); _curve(p, f"M{x-q2:.0f},{y-3} A{a-15},{a-15} 0 0 1 {x+q2:.0f},{y-3}", ln, 4)
def coupling(p, xs, r, w=10):
    y = 384-r+r*.27; rod(p, xs[0], y, xs[-1], y, w)
    for x in xs: p.circ(x, y, 13, "SHINE", 5)
def cylinder(p, x0, x1, y, to, r, f, ln, h=34):
    """An outside cylinder with a simple connecting rod to the wheel `to`."""
    pin = 384-r+r*.27; p.rect(x0, y-h, x1, y+h, f, 8, 7)
    if ln: p.line(x0+14, y-h+15, x1-14, y-h+15, 3, ln); p.line(x0+14, y+h-15, x1-14, y+h-15, 3, ln)
    cx = x1+min(84, (to-x1)*.42); rod(p, x1, y-16, cx+34, y-16, 5); rod(p, x1, y, cx, y, 6); rod(p, cx, y, to, pin, 9)
    p.rect(cx-16, y-15, cx+16, y+15, "STEEL", 4, 5); p.circ(to, pin, 16, "SHINE", 5)
def footplate(p, x0, x1, y, f="BAND", h=16, drop=None):
    """The long plate above the wheels. drop = (x, y): it goes down to the front at this place."""
    if drop:
        dx, dy = drop; p.path(f"M34,{dy} H{dx-46} Q{dx-6},{dy-4} {dx+10},{y} H{x1} V{y+h} H{dx+18} Q{dx},{dy+14} {dx-44},{dy+h} H34Z", f, 6)
    else: p.rect(x0, y, x1, y+h, f, 3, 6)
def steps(p, x, y=250, w=38):
    p.line(x, y, x, 338, 6); p.line(x+w, y, x+w, 338, 6); p.line(x-6, 294, x+w+6, 294, 9); p.line(x-6, 338, x+w+6, 338, 9)
def plate(p, x0, y0, x1, y1, t, f="RED", ink="YELLOW", size=None, edge="YELLOW"):
    p.rect(x0, y0, x1, y1, f, 5, 6)
    if edge: _frame(p, x0+5, y0+5, x1-5, y1-5, edge, 3, 3)
    if t: s = size or (y1-y0)*.62; p.text((x0+x1)/2, (y0+y1)/2+s*.36, t, s, ink)
def arc_name(p, x, r, f="RED", edge="YELLOW", up=0):
    """A curved name plate on a splasher."""
    a = r+22; y = 384-r-up; q = a*.8; d = f"M{x-q:.0f},{y-a*.6:.0f} A{a},{a} 0 0 1 {x+q:.0f},{y-a*.6:.0f}"
    _curve(p, d, "INK", 31); _curve(p, d, edge, 21); _curve(p, d, f, 12)
def tender(p, x0, x1, f, ln, wf, text=None, tink="YELLOW", r=62, wheels=3, top=50, size=60, frame="INK", side="INK"):
    p.rect(x0-44, 112, x0+4, 262, "INK", 3)
    p.path(f"M{x0-10},266 H{x1+8} V314 H{x0-10}Z", frame, 6); w = x1-x0
    xs = [x0+w*q for q in ((.17, .5, .83) if wheels == 3 else (.13, .36, .64, .87))]
    for x in xs: wheel(p, x, r, wf, 10); p.path(f"M{x-48:.0f},290 H{x+48:.0f} L{x+20:.0f},310 L{x+15:.0f},346 H{x-15:.0f} L{x-20:.0f},310Z", "STEEL", 5); p.circ(x, 384-r, 9, "SHINE", 4)
    coal(p, x0+50, x1-130, top+4, 44)
    p.path(f"M{x0},270 V{top-24} H{x0+44} L{x0+74},{top} H{x1-14} Q{x1},{top} {x1},{top+14} V270Z", f, 9)
    if ln: _frame(p, x0+22, top+34, x1-22, 248, ln, 5, 12)
    if text: p.text((x0+x1)/2, 172+size*.3, text, size, tink)
    p.rect(x1, 278, x1+18, 294, "STEEL", 2, 5); p.rect(x1+18, 264, x1+30, 308, "ROOF", 4, 6)
def cab(p, x0, x1, top, y1, f, ln, num=None, ink="YELLOW", size=40, roof="INK", wins="square", over=16, arch=0, open_=False, plate_=True):
    """Side of a cab in front of a tender. open_: the back half has no side, as on old engines."""
    if open_: p.path(f"M{x0},{y1} V{top} H{x1} V{top+44} Q{x1-54},{top+50} {x1-54},{top+104} Q{x1-54},{top+134} {x1},{top+138} V{y1}Z", f, 9)
    else: p.path(f"M{x0},{y1} V{top} H{x1} V{y1}Z", f, 9)
    if arch: p.path(f"M{x0-over},{top+4} Q{(x0+x1)/2},{top-arch*2} {x1+over},{top+4} V{top+15} H{x0-over}Z", roof, 6)
    else: p.path(f"M{x0-6},{top+8} Q{x0-2},{top-12} {x0+16},{top-13} H{x1+over} L{x1+over-5},{top+9}Z", roof, 5)
    m = (x0+x1)/2
    if wins == "square":
        for a, b in ((x0+16, m-5), (m+5, x1-16)): p.glass(a, top+38, b, top+98, 5, 6)
    elif wins == "one": p.glass(x0+18, top+36, x1-(66 if open_ else 18), top+96, 6, 6)
    elif wins == "round": p.circ(x0+(x1-x0)*(.34 if open_ else .5), top+66, 25, "GLASS", 6)
    if num:
        a, b = x0+14, x1-14
        if ln: _frame(p, a, y1-104, b, y1-16, ln, 4)
        p.text(m, y1-60+size*.36, num, size, ink)
def tank_cab(p, x0, x1, top, y1, f, ln, roof="INK", door=None, arch=0, over=14, win=True):
    """Closed cab of a tank engine: a window, a door space, a window. door = (x0, x1)."""
    p.path(f"M{x0},{y1} V{top} H{x1} V{y1}Z", f, 9)
    if arch: p.path(f"M{x0-over},{top+4} Q{(x0+x1)/2},{top-arch*2} {x1+over},{top+4} V{top+15} H{x0-over}Z", roof, 6)
    else: p.path(f"M{x0-over},{top+8} Q{x0-over+4},{top-12} {x0+6},{top-13} H{x1+over} L{x1+over-5},{top+9}Z", roof, 5)
    d0, d1 = door or ((x0+x1)/2-28, (x0+x1)/2+28); p.path(f"M{d0},{y1} V{top+56} Q{d0},{top+28} {d0+26},{top+28} H{d1-26} Q{d1},{top+28} {d1},{top+56} V{y1}Z", "INK", 6)
    if win: p.circ((x0+d0)/2, top+62, min(23, (d0-x0)/2-9), "GLASS", 6)

def narrow_coach(p, x, low="RED", up="IVORY", roof="ROOF", w=900, y0=40, link=True):
    """Small coaches behind a narrow gauge engine."""
    for a in (x, x+w+50, x+2*w+100, x+3*w+150):
        if link: p.link(a-64, a+30, 294)
        p.path(f"M{a+20},284 H{a+w-20} V308 H{a+20}Z", "INK")
        for c in (a+110, a+230, a+w-230, a+w-110): p.circ(c, 344, 40, "INK"); p.circ(c, 344, 26, "SHINE"); p.circ(c, 344, 12, "INK")
        p.rect(a, y0+20, a+w, 288, low, 8, 9); p.rect(a+8, y0+44, a+w-8, 176, up, 4)
        p.path(f"M{a-10},{y0+30} Q{a-6},{y0} {a+34},{y0-4} H{a+w-34} Q{a+w+6},{y0} {a+w+10},{y0+30}Z", roof, 7)
        for q in range(int(a)+34, int(a+w)-130, 140): p.glass(q, y0+54, q+112, 166, 8, 6)
def ng_rear(p, x, y=290): p.rect(x, y-9, x+26, y+9, "STEEL", 3, 5); p.rect(x+26, y-18, x+38, y+18, "ROOF", 4, 5)
def ng_front(p, y=286, f="RED"):
    p.rect(26, y-24, 52, y+24, f, 3, 6); p.rect(6, y-7, 26, y+7, "STEEL", 2, 5); p.rect(-6, y-20, 8, y+20, "ROOF", 5, 6)

# ---- Wales, narrow gauge ---------------------------------------------------------------
def talyllyn():
    p = Pen(); p.rail(-30, 5200); f, ln = "NAVY", "RED"; W = (330, 560); r = 74
    p.path("M36,258 H1010 V300 H36Z", "RED", 6)
    smokebox(p, 150, 300, 66, 250); boiler(p, 296, 660, 120, 246, f, ln)
    p.path("M292,214 V88 Q294,52 330,50 H620 Q656,52 658,88 V214 Q474,232 292,214Z", f, 9)                # saddle tank
    _curve(p, "M314,196 V92 Q316,74 334,72 H616 Q634,74 636,92 V196", ln, 5); p.text(475, 152, "TAL-Y-LLYN", 50, "YELLOW")
    chimney(p, 222, 70, -46, 66); p.rect(182, -54, 262, -40, "BAND", 5, 6); p.rect(440, 22, 482, 50, "YELLOW", 6, 6)
    dome(p, 610, 50, 52, 40, "YELLOW")
    p.rect(34, 244, 1020, 262, "BAND", 3, 6)
    drivers(p, W, r, f, 9); wheel(p, 856, 54, f, 8)
    cylinder(p, 150, 262, 292, W[1], r, f, ln, 32); coupling(p, W, r)
    p.path("M690,246 V22 H930 V246Z", f, 9); p.path("M676,26 Q810,-16 946,26 V40 H676Z", "INK", 6)
    p.circ(738, 86, 27, "GLASS", 6); p.path("M796,246 V110 Q800,66 846,66 H930 V246Z", "INK", 6); _frame(p, 704, 136, 780, 232, ln, 4, 6); p.text(742, 200, "1", 48, "YELLOW")
    p.path("M880,246 V136 H1014 V246Z", f, 9); _frame(p, 896, 152, 998, 232, ln, 4, 6); coal(p, 902, 1004, 134, 26)
    ng_front(p); lamp(p, 216); ng_rear(p, 1016)
    if T.FOLLOW: narrow_coach(p, 1090, "RED", "RED", "ROOF", 700, 50)
    return "".join(p.o)

def double_fairlie():
    """David Lloyd George, a double Fairlie: two boilers, a chimney at each end and one cab in the middle.
    Each end has its own two pairs of wheels and its cylinder, on a frame that turns on the bends."""
    p = Pen(); p.rail(3, 5200); f, ln = "RED", "YELLOW"; r = 58
    p.o.append('<g transform="translate(35,0)">')                                                   # the place that whole.json gives
    if T.FOLLOW: p.rect(1726, 283, 1836, 297, "STEEL", 2, 5); narrow_coach(p, 1809, "RED", "IVORY", "ROOF", 876, 30, link=False)
    def bogie(m):
        """Two wheels and one cylinder. m: gives the place at this end."""
        x0, x1 = sorted((m(108), m(500))); p.rect(x0, 268, x1, 312, "INK", 4, 6)
        for x in (270, 480): wheel(p, m(x), r, "SHINE", 9); weight(p, m(x), r, "SHINE")
        y = 344; rod(p, m(270), y, m(480), y, 9); rod(p, m(178), 306, m(240), 306, 6); rod(p, m(240), 306, m(480), y, 8)
        p.rect(m(240)-13, 293, m(240)+13, 319, "STEEL", 4, 5)
        for x in (270, 480): p.circ(m(x), y, 12, "SHINE", 5)
        p.rect(m(128)-50, 274, m(128)+50, 338, f, 8, 7); _frame(p, m(128)-36, 288, m(128)+36, 324, ln, 3, 4)
    def end(m):
        """Smokebox, chimney, boiler and side tank of one end."""
        flip = m(0) != 0
        if flip: p.o.append('<g transform="translate(1738,0) scale(-1,1)">')                      # no text in this part
        dome(p, 584, 100, 100, 136, f, "YELLOW")
        smokebox(p, 78, 200, 70, 256)
        chimney(p, 139, 58, -46, 70); p.rect(102, -55, 176, -41, "BAND", 5, 6)
        _curve(p, "M196,84 H470 Q500,84 500,56 H532", "INK", 15); _curve(p, "M196,84 H470 Q500,84 500,56 H532", "YELLOW", 6)   # brass steam pipe
        p.path("M196,256 V104 H694 V256Z", f, 9)
        _curve(p, "M264,236 V126 H672 V236 H264", ln, 5)
        p.rect(198, 116, 242, 248, f, 14, 7); p.line(202, 140, 238, 140, 4, ln); p.line(202, 226, 238, 226, 4, ln)      # air drum
        if flip: p.o.append("</g>")
    left, right = (lambda x: x), (lambda x: 1738-x)
    bogie(left); bogie(lambda x: 1738-x)
    end(left); end(right)
    # the cab in the middle
    p.path("M694,256 V-28 H1044 V256Z", f, 9)
    p.path("M672,-24 Q684,-46 724,-48 H1014 Q1054,-46 1066,-24 V-12 H672Z", "INK", 6)
    p.glass(712, 16, 802, 112, 10, 6); p.glass(936, 16, 1026, 112, 10, 6)
    p.path("M818,250 V40 Q818,14 844,14 H894 Q920,14 920,40 V250Z", "INK", 6)                     # door
    _frame(p, 712, 140, 802, 234, ln, 5, 6); _frame(p, 936, 140, 1026, 234, ln, 5, 6)
    p.path("M40,250 H1698 V268 H40Z", "BAND", 6)
    plate(p, 306, 154, 640, 212, "DAVID LLOYD GEORGE", "INK", "YELLOW", 29)
    plate(p, 1180, 154, 1420, 212, "No. 12", "INK", "YELLOW", 34)
    p.circ(140, 158, 29, "BAND", 5); p.circ(140, 158, 24, "INK"); p.text(140, 168, "12", 28, "YELLOW")
    p.circ(1598, 158, 29, "BAND", 5); p.circ(1598, 158, 24, "INK"); p.text(1598, 168, "12", 28, "YELLOW")
    ng_front(p, 290); lamp(p, 220, 58)
    p.o.append('<g transform="translate(1738,0) scale(-1,1)">'); ng_front(p, 290); p.o.append("</g>")     # the other buffer
    p.o.append("</g>"); return "".join(p.o)

def garratt():
    """Two engine units, with the boiler on a bridge between them."""
    p = Pen(); p.rail(-30, 5200); f, ln = "GREEN", "YELLOW"; r = 60
    for s in (0, 1):
        m = (lambda x: 2560-x) if s else (lambda x: x)
        a, b = sorted((m(40), m(870))); p.rect(a, 248, b, 306, "INK", 4, 6)
        for x in (150, 800): wheel(p, m(x), 40, "SHINE", 8)
        for x in (330, 470, 610): wheel(p, m(x), r, "SHINE", 9); weight(p, m(x), r, "SHINE")
        a, b = sorted((m(180), m(276))); p.rect(a, 246, b, 318, "BAND", 8, 7); rod(p, m(276), 284, m(380), 284, 6); rod(p, m(380), 284, m(470), 340, 9)
        rod(p, m(330), 340, m(610), 340, 10); p.rect(min(m(364), m(396)), 268, max(m(364), m(396)), 300, "STEEL", 4, 5)
        for x in (330, 470, 610): p.circ(m(x), 340, 12, "SHINE", 5)
    p.path("M80,250 V104 Q84,44 150,40 H600 Q640,42 640,84 V250Z", f, 9); _curve(p, "M104,232 V110 Q108,66 154,64 H596 Q616,66 616,88 V232Z", ln, 5); p.text(366, 176, "W H R", 76, "YELLOW")     # front water tank
    p.rect(300, 26, 380, 42, "BAND", 4, 6); p.path("M690,216 H1880 V262 H690Z", "INK", 6)
    smokebox(p, 730, 880, 24, 216); boiler(p, 876, 1500, 24, 210, f, ln, (884, 1050, 1220, 1390), "ROOF")
    chimney(p, 806, 84, -40, 24); dome(p, 1130, 108, 26, 58, f); dome(p, 1310, 86, 26, 44, f); valves(p, 1430, 24)
    p.path("M1500,250 V6 H1720 V250Z", f, 9); p.path("M1482,10 Q1610,-30 1738,10 V24 H1482Z", "INK", 6)
    p.glass(1522, 52, 1592, 122, 6, 6); p.path("M1628,250 V80 Q1630,52 1658,52 H1720 V250Z", "INK", 6); plate(p, 1518, 150, 1606, 206, "143", "RED", "YELLOW", 38)
    p.path("M1810,250 V8 H2440 Q2474,10 2476,46 V250Z", f, 9); _frame(p, 1834, 40, 2452, 232, ln, 5, 12); p.text(2142, 164, "W  H  R", 84, "YELLOW"); coal(p, 1850, 2240, 8, 34)
    p.path("M34,262 H64 V330 L20,350 L36,312Z", "RED", 6); p.circ(150, 14, 22, "WHITE", 6); p.line(150, 36, 150, 46, 6)
    p.rect(2520, 276, 2552, 298, "STEEL", 3, 5)
    if T.FOLLOW: narrow_coach(p, 2600, "RED", "IVORY")
    return "".join(p.o)

def snowdon():
    """A mountain engine with high side tanks. The boiler leans a little, so it is level on the hill. It pushes one coach."""
    p = Pen(); p.rail(-30, 5200); f, ln = "GREEN", "YELLOW"
    for x in range(170, 5200, 30): p.rect(x, 371, x+15, 386, "STEEL")                              # the toothed rail between the rails
    p.path("M70,262 H1050 V300 H70Z", "INK", 6)
    wheel(p, 300, 50, "RED", 8); wheel(p, 540, 50, "RED", 8); wheel(p, 860, 40, "RED", 8)
    rod(p, 300, 346, 540, 346, 10)
    for x in (300, 540): p.circ(x, 346, 12, "SHINE", 5)
    p.path("M150,262 V104 Q154,80 190,78 H300 V262Z", "INK", 6)                                    # smokebox
    p.path("M222,82 L214,-36 H266 L262,82Z", "INK", 6); p.rect(204, -52, 276, -34, "INK", 6, 6)       # chimney
    p.path("M296,100 L670,66 V130 H296Z", "BAND", 8); dome(p, 470, 92, 90, 62, "BAND", "YELLOW")     # top of the boiler, not painted green
    p.path("M290,266 V120 H670 V266Z", f, 9); _frame(p, 310, 140, 650, 246, ln, 5, 10); plate(p, 385, 168, 575, 216, "WYDDFA", "RED", "YELLOW", 32)
    p.path("M670,266 V-6 H980 V266Z", f, 9); p.path("M646,4 Q825,-46 1010,4 V20 H646Z", "INK", 6)
    p.glass(700, 40, 786, 118, 8, 6); p.path("M820,190 V60 Q822,36 850,36 H950 V190Z", "INK", 6)
    _frame(p, 694, 146, 956, 246, ln, 5, 8); p.text(748, 222, "3", 66, "YELLOW")
    coal(p, 992, 1050, 150, 24); p.path("M980,266 V150 H1060 V266Z", f, 9)                         # coal bunker
    p.rect(160, 278, 262, 330, "RED", 8, 7)                                                        # cylinder
    rod(p, 262, 304, 540, 346, 8)
    p.rect(44, 264, 74, 312, "RED", 3, 6); p.circ(110, 242, 13, "WHITE", 6)
    if T.FOLLOW:
        p.path("M1110,284 H2700 V306 H1110Z", "INK")
        for c in (1260, 1400, 2300, 2440): p.circ(c, 344, 40, "INK"); p.circ(c, 344, 26, "SHINE"); p.circ(c, 344, 12, "INK")
        p.rect(1080, 40, 2700, 288, "RED", 12, 9); p.path("M1064,52 Q1070,14 1120,10 H2660 Q2710,14 2716,52Z", "ROOF", 7); p.rect(1090, 76, 2690, 176, "IVORY", 6)
        for q in range(1112, 2560, 178): p.glass(q, 82, q+150, 170, 8, 6)
    return "".join(p.o)

def rheidol():
    p = Pen(); p.rail(-30, 5200); f, ln = "SKY", "WHITE"; W = (392, 540, 688); r = 58
    p.path("M36,248 H1150 V306 H36Z", "INK", 6)
    smokebox(p, 180, 320, 40, 246); boiler(p, 316, 800, 44, 240, f, ln, (326,))
    chimney(p, 250, 78, -44, 40); p.rect(204, -52, 296, -38, "YELLOW", 5, 6); bonnet(p, 560, 46); dome(p, 690, 88, 46, 52, f)
    for x in (210, 1000): wheel(p, x, 44, "BAND", 8)
    drivers(p, W, r, "BAND", 9)
    p.path("M328,250 V104 H800 V250Z", f, 9); _frame(p, 348, 124, 782, 232, ln, 5, 12); plate(p, 452, 156, 690, 202, "PRINCE OF WALES", "RED", "YELLOW", 23)
    p.path("M150,250 L190,240 H1150 V258 H150Z", "BAND", 6)
    cylinder(p, 200, 316, 284, W[1], r, f, ln, 36); coupling(p, W, r)
    tank_cab(p, 800, 1010, 4, 252, f, ln, arch=26, over=20, door=(888, 960)); p.path("M980,252 V110 H1140 V252Z", f, 9); _frame(p, 998, 128, 1122, 234, ln, 5, 10); p.text(1060, 200, "9", 56, "WHITE"); coal(p, 1024, 1130, 108, 24)
    ng_front(p, 282); lamp(p, 222); ng_rear(p, 1150, 284)
    if T.FOLLOW: narrow_coach(p, 1220, "UMBER", "IVORY")
    return "".join(p.o)

def the_earl():
    p = Pen(); p.rail(-30, 5200); f, ln = "FOREST", None; W = (330, 510, 690); r = 72
    p.path("M36,250 H1000 V304 H36Z", "INK", 6)
    smokebox(p, 140, 290, 50, 246); boiler(p, 286, 640, 54, 240, f, "BAND", (296, 420))
    chimney(p, 214, 76, -44, 50); p.rect(170, -54, 258, -40, "ORANGE", 5, 6); dome(p, 480, 96, 56, 60, f, "YELLOW")
    drivers(p, W, r, "BAND", 10)
    p.path("M296,250 V126 H640 V250Z", f, 9); p.text(376, 214, "G", 60, "YELLOW"); p.text(596, 214, "W", 60, "YELLOW"); plate(p, 418, 160, 548, 222, "822", "BAND", "YELLOW", 44)
    p.rect(34, 242, 1000, 260, "BAND", 3, 6)
    cylinder(p, 150, 270, 288, W[1], r, f, None, 34); coupling(p, W, r)
    tank_cab(p, 640, 860, 4, 248, f, ln, arch=26, over=20, door=(724, 800)); p.path("M830,248 V120 H990 V248Z", f, 9); coal(p, 850, 980, 118, 24)
    ng_front(p); lamp(p, 214); ng_rear(p, 1002)
    if T.FOLLOW: narrow_coach(p, 1080, "UMBER", "IVORY")
    return "".join(p.o)

def maid_marian():
    """A small quarry engine: the water tank sits on the boiler like a saddle."""
    p = Pen(); p.rail(-30, 5200); f, ln = "RED", "YELLOW"; W = (340, 580); r = 70
    p.path("M36,262 H880 V304 H36Z", "INK", 6)
    smokebox(p, 150, 290, 92, 256); p.path("M284,250 V130 H640 V250Z", "INK", 8)
    p.path("M284,214 V100 Q286,62 324,60 H600 Q638,62 640,100 V214 Q462,230 284,214Z", f, 9); _curve(p, "M304,196 V104 Q306,84 326,82 H598 Q618,84 620,104 V196Z", ln, 5)
    plate(p, 360, 122, 566, 166, "MAID MARIAN", "BAND", "YELLOW", 25)
    chimney(p, 220, 66, -50, 92); p.rect(180, -58, 260, -44, "BAND", 5, 6); dome(p, 552, 56, 62, 46, "YELLOW")
    p.rect(34, 248, 890, 266, "BAND", 3, 6)
    drivers(p, W, r, "RED", 9); cylinder(p, 150, 268, 294, W[1], r, f, ln, 33); coupling(p, W, r)
    p.path("M640,250 V20 H700 V130 Q704,150 724,150 H880 V250Z", f, 9); p.path("M828,150 V28 H848 V150Z", f, 6); p.path("M622,24 Q750,-14 872,24 V38 H622Z", "INK", 6)
    p.circ(669, 84, 19, "GLASS", 5); _frame(p, 660, 170, 862, 236, ln, 4, 8)
    ng_front(p, 288); lamp(p, 222); ng_rear(p, 886, 290)
    if T.FOLLOW: narrow_coach(p, 960, "RED", "IVORY")
    return "".join(p.o)

# ---- England, narrow gauge ----------------------------------------------------------------
def green_goddess():
    """A small copy of a big express engine: one third of the size."""
    p = Pen(); p.rail(-30, 5200); f, ln = "LEAF", "WHITE"; lead, drv, r = (130, 310), (480, 690, 900), 94
    p.path("M36,248 H170 L230,198 H1330 V262 H1260 L1200,306 H1020 L980,322 H84 L36,300Z", "INK", 6)
    boiler(p, 420, 1140, 26, 196, f, ln, (430, 590, 760, 920), None, 8); smokebox(p, 206, 426, 22, 196)
    chimney(p, 312, 96, -28, 22); dome(p, 830, 100, 14, 36, f); valves(p, 1050, 8)
    splash(p, drv, r, 200, f, ln); footplate(p, 0, 1330, 198, "BAND", 16, (190, 234))
    for x in lead: wheel(p, x, 46, f, 10)
    wheel(p, 1150, 52, f, 10); drivers(p, drv, r, f, 14); M.motion(p, (190, 312), drv, r, f, ln); arc_name(p, 690, r)
    buffer(p); lamp(p, 212); cab(p, 1140, 1320, 4, 240, f, ln, "1", "YELLOW", 60, wins="one", open_=True); steps(p, 1286)
    tender(p, 1370, 2040, f, ln, f, "RH&amp;DR", "YELLOW", 58, 4)
    if T.FOLLOW: narrow_coach(p, 2110, "RED", "IVORY")
    return "".join(p.o)

def lyn():
    p = Pen(); p.rail(-30, 5200); f, ln = "GREEN", "BAND"; W = (430, 640); r = 66
    p.path("M36,250 H1160 V304 H36Z", "INK", 6); p.path("M20,262 H70 V326 L-4,352 L14,310Z", "RED", 6)                     # cow catcher
    smokebox(p, 190, 330, 50, 244); boiler(p, 326, 780, 54, 236, f, ln, (336,))
    chimney(p, 262, 70, -52, 50); p.rect(222, -60, 302, -46, "BAND", 5, 6); dome(p, 440, 82, 56, 78, f); dome(p, 570, 82, 56, 78, f); dome(p, 690, 60, 56, 60, f)
    for x in (210, 960): wheel(p, x, 44, f, 8)
    drivers(p, W, r, f, 9)
    p.path("M350,250 V112 H790 V250Z", f, 9); _frame(p, 368, 128, 772, 236, ln, 4, 10); p.text(570, 180, "SOUTHERN", 52, "YELLOW"); p.text(570, 228, "762", 48, "YELLOW")
    p.rect(120, 246, 1160, 262, "BAND", 3, 6); cylinder(p, 214, 330, 286, W[1], r, f, None, 34); coupling(p, W, r)
    tank_cab(p, 790, 990, 2, 250, f, ln, roof="ROOF", arch=22, over=26, door=(890, 958), win=False); p.glass(808, 46, 872, 116, 6, 6); plate(p, 806, 160, 878, 200, "LYN", "RED", "YELLOW", 28)
    p.path("M968,250 V116 H1150 V250Z", f, 9); _frame(p, 986, 132, 1132, 236, ln, 4, 8); coal(p, 986, 1140, 114, 24)
    p.circ(120, 206, 26, "INK", 6); p.circ(112, 206, 15, "WHITE", 4); p.line(120, 232, 120, 252, 7); ng_rear(p, 1160, 288)
    if T.FOLLOW: narrow_coach(p, 1230, "RED", "WHITE")
    return "".join(p.o)

def chaloner():
    """The boiler stands up, like a bottle."""
    p = Pen(); p.rail(-30, 5200); f, ln = "BAND", "RED"; W = (230, 640); r = 74
    p.path("M36,248 H840 V300 H36Z", "INK", 6); _frame(p, 56, 258, 820, 290, ln, 4, 4)
    p.path("M330,250 V62 Q332,40 356,38 H520 Q544,40 546,62 V250Z", f, 9)
    for y in (80, 144, 214): p.line(334, y, 542, y, 6, "YELLOW")
    chimney(p, 438, 60, -122, 38); p.rect(398, -128, 478, -114, "YELLOW", 5, 6); dome(p, 512, 34, 42, 34, "YELLOW")
    for x in (262, 306):                                                                                         # upright cylinders in front
        p.rect(x-18, 66, x+18, 158, "RED", 6, 6); p.line(x, 158, x, 236, 9, "ROOF")
    p.path("M70,248 V130 H216 V248Z", f, 9); _frame(p, 88, 148, 198, 232, ln, 5, 8)
    p.path("M640,248 V120 H790 V248Z", f, 9); _frame(p, 658, 138, 772, 232, ln, 5, 8); coal(p, 660, 772, 118, 24)
    p.line(590, 246, 590, -40, 9); p.line(808, 246, 808, -40, 9); p.path("M556,-36 Q700,-78 842,-36 V-22 H556Z", "INK", 6)
    p.circ(616, 60, 22, "YELLOW", 6); p.circ(616, 60, 14, "WHITE", 3); p.line(616, 82, 616, 180, 7)                # pressure gauge
    drivers(p, W, r, "RED", 9, bal=False); coupling(p, W, r); p.rect(66, 296, 96, 314, "STEEL", 3, 5)
    ng_front(p, 278); ng_rear(p, 842, 280)
    if T.FOLLOW:
        for x in range(930, 5200, 490):
            p.link(x-95, x+30, 300)
        for x in range(930, 5200, 490):                                                                              # sand wagons
            p.path(f"M{x+20},290 H{x+400} V312 H{x+20}Z", "INK")
            for c in (x+110, x+310): p.circ(c, 344, 40, "INK"); p.circ(c, 344, 26, "SHINE"); p.circ(c, 344, 12, "INK")
            p.path(f"M{x+10},130 L{x+60},110 L{x+200},84 L{x+350},108 L{x+410},130Z", "CREAM", 6); p.path(f"M{x},130 H{x+420} L{x+320},286 H{x+100}Z", "STEEL", 9)
    return "".join(p.o)

# ---- standard gauge: tank engines ----------------------------------------------------------
def m7():
    p = Pen(); p.rail(-30, 5200); f, ln = "BAND", "RED"; W = (250, 480); r = 85
    p.path("M36,248 H1010 V300 H36Z", "INK", 6)
    smokebox(p, 110, 260, 36, 246); boiler(p, 256, 560, 40, 230, f, ln, (266, 400)); chimney(p, 186, 74, -24, 36); dome(p, 410, 96, 42, 56, f); valves(p, 520, 40)
    splash(p, W[:1], r, 222, f, ln)
    for x in (780, 930): wheel(p, x, 55, "SHINE", 10)
    drivers(p, W, r, "SHINE", 14); coupling(p, W, r)
    p.path("M350,240 V96 H560 V240Z", f, 9); _frame(p, 368, 114, 544, 224, ln, 5, 10); footplate(p, 34, 1010, 238); p.path("M330,236 H350 V250 H330Z", f)
    tank_cab(p, 560, 760, 2, 240, f, ln, arch=16, over=16, door=(640, 710), win=False); p.glass(578, 48, 628, 112, 6, 6)
    p.path("M730,240 V84 H1000 V240Z", f, 9); _frame(p, 750, 104, 982, 224, ln, 5, 10); p.text(866, 184, "30053", 62, "WHITE"); coal(p, 760, 980, 82, 30)
    buffer(p); lamp(p, 204); rear(p, 1010); steps(p, 652)
    if T.FOLLOW: old_coach(p, 1100, "GREEN")
    return "".join(p.o)

def calbourne():
    p = Pen(); p.rail(-30, 5200); f, ln = "GREEN", "CREAM"; W = (225, 435); r = 74
    p.path("M36,250 H900 V300 H36Z", "INK", 6)
    smokebox(p, 100, 230, 48, 248); boiler(p, 226, 510, 52, 230, f, ln, (236,)); chimney(p, 166, 68, -22, 48); dome(p, 372, 88, 54, 56, f); valves(p, 478, 52)
    splash(p, W[:1], r, 232, f, None)
    for x in (670, 810): wheel(p, x, 46, f, 9)
    drivers(p, W, r, f, 12); coupling(p, W, r)
    p.rect(252, 74, 300, 168, "BAND", 5, 6); p.rect(258, 168, 294, 236, "STEEL", 4, 6); p.line(264, 100, 288, 100, 4, "SHINE"); p.line(264, 116, 288, 116, 4, "SHINE")     # air pump
    p.path("M318,240 V98 H510 V240Z", f, 9); _frame(p, 334, 114, 496, 226, ln, 4, 10); p.text(415, 162, "SOUTHERN", 24, "YELLOW"); plate(p, 356, 182, 474, 212, "CALBOURNE", "RED", "YELLOW", 16, None)
    footplate(p, 34, 900, 238); tank_cab(p, 510, 680, 8, 240, f, ln, roof="ROOF", arch=16, over=16, door=(580, 640), win=False); p.circ(545, 74, 22, "GLASS", 6)
    p.path("M656,240 V72 H890 V240Z", f, 9); _frame(p, 674, 92, 872, 224, ln, 4, 10); p.text(773, 188, "24", 82, "YELLOW"); coal(p, 676, 880, 70, 32)
    buffer(p); lamp(p, 206); rear(p, 900)
    if T.FOLLOW: old_coach(p, 990, "GREEN")
    return "".join(p.o)

def bluebell():
    p = Pen(); p.rail(-30, 5200); f, ln = "BLUE", "PASTEL"; W = (190, 355, 520); r = 57
    p.path("M36,262 H690 V306 H36Z", "RED", 6)
    smokebox(p, 92, 200, 104, 254); boiler(p, 196, 440, 106, 246, f, ln); chimney(p, 146, 56, 6, 104); dome(p, 330, 76, 108, 62, "YELLOW", "YELLOW")
    p.rect(30, 248, 700, 266, "UMBER", 3, 6); drivers(p, W, r, f, 10); coupling(p, W, r)
    p.path("M184,250 V142 H450 V250Z", f, 9); _frame(p, 200, 156, 434, 238, ln, 6, 12); p.text(317, 190, "BLUEBELL", 34, "YELLOW"); p.circ(317, 214, 13, "WHITE", 4); p.circ(317, 214, 6, "GREEN")
    p.path("M446,252 V56 H610 V252Z", f, 9); p.path("M434,58 Q528,26 622,58 V70 H434Z", "WHITE", 7); p.circ(486, 112, 23, "YELLOW", 5); p.circ(486, 112, 16, "GLASS", 4)
    p.rect(522, 84, 580, 250, "INK", 6, 6); _frame(p, 458, 160, 512, 238, ln, 4, 6)
    p.path("M596,252 V142 H692 V252Z", f, 9); _frame(p, 610, 158, 678, 238, ln, 4, 8); p.text(644, 212, "323", 34, "YELLOW"); coal(p, 610, 684, 140, 22)
    buffer(p, 286); lamp(p, 226); rear(p, 692, 286); p.line(530, 274, 530, 336, 6); p.line(574, 274, 574, 336, 6); p.line(522, 336, 582, 336, 9)
    if T.FOLLOW: old_coach(p, 780, "RED")
    return "".join(p.o)

def pannier():
    """Water tanks on the two sides of the boiler, with air below them."""
    p = Pen(); p.rail(-30, 5200); f, ln = "UMBER", "CREAM"; W = (215, 435, 680); r = 70
    p.path("M36,246 H940 V302 H36Z", "INK", 6)
    smokebox(p, 96, 220, 34, 244); p.path("M216,150 H650 V240 H216Z", "INK", 6); p.path("M250,150 H330 V240 H250Z", "STEEL", 5)
    drivers(p, W, r, "UMBER", 11); splash(p, W[1:2], r, 230, f)
    p.path("M200,168 V48 Q202,24 226,24 H650 V168Z", f, 9); _frame(p, 220, 46, 632, 150, ln, 5, 14); p.text(428, 118, "G.N. &amp; S.R.", 58, "YELLOW")
    chimney(p, 156, 74, -20, 34); p.rect(112, -28, 200, -14, "ORANGE", 5, 6); dome(p, 390, 92, 26, 54, "YELLOW"); bonnet(p, 540, 26, 40)
    footplate(p, 34, 940, 236); coupling(p, W, r)
    tank_cab(p, 650, 820, -4, 240, f, ln, arch=14, over=16, door=(716, 780), win=False); p.glass(664, 40, 704, 100, 5, 5); plate(p, 662, 128, 708, 164, None, "RED")
    p.path("M794,240 V76 H930 V240Z", f, 9); _frame(p, 812, 96, 912, 222, ln, 5, 10); p.text(862, 176, "5775", 40, "YELLOW"); coal(p, 812, 922, 74, 28)
    buffer(p); lamp(p, 204); rear(p, 940); steps(p, 730)
    if T.FOLLOW: coach(p, 1030, "RED", "IVORY")
    return "".join(p.o)

def goliath():
    """GWR 5239: a long boiler, side tanks, four pairs of driving wheels and the name on the smokebox."""
    p = Pen(); p.rail(-30, 5200); f = "GREEN"; W = (480, 672, 862, 1052); r = 70
    p.path("M36,246 H1240 V302 H36Z", "INK", 6)
    p.rect(320, 150, 640, 232, "INK", 0, 8)                                            # space below the boiler
    p.path("M326,42 H700 V172 H326Z", f, 9)
    for x in (336, 440): p.line(x, 48, x, 166, 6, "INK")
    smokebox(p, 150, 330, 34, 224)
    chimney(p, 236, 72, -20, 40); p.rect(190, -30, 282, -14, "INK", 8, 6)
    bonnet(p, 432, 42, 62)
    plate(p, 160, 96, 318, 140, "GOLIATH", "BAND", "WHITE", 29, edge="WHITE")
    p.line(176, 68, 700, 68, 4, "STEEL")                                               # hand rail
    wheel(p, 184, 50, "BAND", 9, "BAND"); drivers(p, W, r, "BAND", 12, "BAND")
    p.path("M470,234 V66 H956 V234Z", f, 9); _frame(p, 486, 82, 940, 220, "INK", 4, 8)
    p.text(578, 164, "GREAT", 46, "YELLOW"); p.text(822, 164, "WESTERN", 46, "YELLOW")
    p.path("M100,240 L150,212 H300 V226 H164 L112,254 H34 V240Z", "INK", 6); p.rect(290, 228, 1240, 244, "INK", 3, 6)
    cylinder(p, 262, 372, 286, W[1], r, "BAND", None, 36); coupling(p, W, r)
    p.path("M956,240 V6 H1110 V66 H1236 V240Z", f, 9); p.path("M944,16 Q950,-14 970,-15 H1134 L1128,11Z", "INK", 5)
    p.glass(974, 36, 1008, 92, 14, 6); p.path("M1022,110 V44 Q1024,30 1040,30 H1096 V110Z", "INK", 6)
    p.line(1112, 66, 1112, 234, 5, "INK")
    plate(p, 1130, 112, 1218, 162, "5239", "BAND", "WHITE", 30, edge="WHITE")
    coal(p, 1112, 1230, 64, 24)
    steps(p, 1188, 244, 34)
    buffer(p); lamp(p, 214, 100); rear(p, 1240)
    if T.FOLLOW: coach(p, 1330, "UMBER", "IVORY")
    return "".join(p.o)

def caley_tank():
    p = Pen(); p.rail(-30, 5200); f, ln = "SKY", "WHITE"; W = (250, 490); r = 88
    p.path("M36,246 H1040 V300 H36Z", "RED", 6)
    smokebox(p, 116, 266, 30, 244); boiler(p, 262, 580, 34, 224, f, ln, (272, 400)); chimney(p, 192, 76, -26, 30); dome(p, 420, 100, 36, 60, f); valves(p, 540, 34)
    splash(p, W[:1], r, 218, f, ln)
    for x in (800, 960): wheel(p, x, 48, f, 9)
    drivers(p, W, r, f, 14); coupling(p, W, r)
    p.path("M362,238 V96 H580 V238Z", f, 9); _frame(p, 380, 114, 564, 222, ln, 5, 10); p.text(424, 186, "C", 58, "YELLOW"); p.text(520, 186, "R", 58, "YELLOW")
    footplate(p, 34, 1040, 236, "UMBER"); tank_cab(p, 580, 780, -2, 238, f, ln, roof="WHITE", arch=16, over=16, door=(660, 730), win=False); p.glass(598, 44, 648, 108, 6, 6)
    p.path("M752,238 V84 H1030 V238Z", f, 9); _frame(p, 772, 104, 1010, 222, ln, 5, 10); p.circ(891, 164, 45, "RED", 5); p.text(891, 178, "419", 42, "YELLOW"); coal(p, 780, 1010, 82, 30)
    buffer(p); lamp(p, 200); rear(p, 1040); steps(p, 674)
    if T.FOLLOW: old_coach(p, 1130, "RED")
    return "".join(p.o)

# ---- standard gauge: engines with a tender ---------------------------------------------------
def western(num, r, f, wf, name, cabtop=2, wide=0):
    """The Great Western 4-6-0 family: Hall and Manor."""
    p = Pen(); p.rail(-30, 5200); ln = "ORANGE"; lead, drv = (125, 335), (502, 715, 950)
    p.path("M36,246 H190 L236,206 H1160 V262 H1070 L1040,300 H84 L36,300Z", "INK", 6)
    p.path(f"M400,{34-wide} L760,{18-wide} V212 H400Z", f, 9); p.path(f"M760,{12-wide} H990 V236 H830 L790,200 H760Z", f, 9); smokebox(p, 190, 406, 28-wide, 204)
    for x in (412, 560, 768): p.line(x, 40-wide if x < 600 else 22-wide, x, 196, 5, ln)
    chimney(p, 296, 84, -20, 28-wide); p.rect(246, -28, 346, -14, "ORANGE", 5, 6); bonnet(p, 690, 22-wide, 44)
    splash(p, drv, r, 206, f, "YELLOW"); footplate(p, 0, 1160, 204, "BAND", 16, (170, 238))
    for x in lead: wheel(p, x, 46, wf, 10)
    drivers(p, drv, r, wf, 14); cylinder(p, 176, 300, 288, drv[1], r, f, ln, 38); coupling(p, drv, r, 11)
    arc_name(p, 715, r, "INK"); buffer(p); lamp(p, 212)
    cab(p, 990, 1150, cabtop, 240, f, None, None, open_=False, wins=None); p.glass(1006, cabtop+38, 1066, cabtop+98, 5, 6); p.path(f"M1090,240 V{cabtop+72} Q1092,{cabtop+36} 1126,{cabtop+34} H1150 V240Z", "INK", 6)
    plate(p, 1002, 150, 1080, 200, num, "BAND", "YELLOW", 28); steps(p, 1106)
    tender(p, 1200, 1880, f, ln, wf, None, r=62)
    if T.FOLLOW: coach(p, 1950, "UMBER", "IVORY")
    return "".join(p.o)
def hagley_hall(): return western("4930", 91, "GREEN", "BAND", "HAGLEY HALL", 0, 4)
def odney_manor(): return western("7828", 86, "GREEN", "BAND", "ODNEY MANOR", 4)

def a4():
    """The streamlined engine: a wedge front, and curved covers over the wheels."""
    p = Pen(); p.rail(-30, 5200); f = "BLUE"; lead, drv, trail, r = (130, 320), (500, 721, 942), 1222, 101
    p.path("M36,262 H1390 V280 H1300 L1240,308 H1050 L1010,322 H84 L36,304Z", "INK", 6)
    p.rect(200, 236, 1300, 290, "INK"); p.path("M60,262 Q86,150 214,60 Q290,8 400,0 L1200,-10 V240 H60Z", f, 9)
    p.path("M60,262 Q86,150 214,60 Q290,8 400,0 H452 Q440,120 330,196 Q250,240 236,262Z", "INK", 9)                           # dark smokebox
    _curve(p, "M456,6 Q446,124 336,200", "WHITE", 5)
    chimney(p, 380, 110, -28, 4); p.rect(850, -24, 930, -4, f, 8, 6); valves(p, 1110, -8)
    for x in (640, 830, 1020): p.line(x, 0, x, 196, 5, "WHITE")
    plate(p, 600, 58, 900, 104, "SIR NIGEL GRESLEY", "RED", "YELLOW", 27)
    for x in lead: wheel(p, x, 48, f, 10)
    wheel(p, trail, 56, f, 10); drivers(p, drv, r, f, 16)
    p.path(f"M{trail-60},296 H{trail+60} L{trail+18},312 L{trail+12},344 H{trail-12} L{trail-18},312Z", "STEEL", 6); p.circ(trail, 328, 9, "SHINE", 4)
    p.path("M36,262 Q250,262 330,214 Q400,190 500,190 H1000 Q1130,192 1200,236 L1392,240 V258 H1190 Q1110,214 1000,210 H500 Q410,212 350,234 Q260,286 36,286Z", "INK", 5)
    M.motion(p, (196, 322), drv, r, f, "WHITE"); buffer(p, 288); p.circ(150, 196, 12, "WHITE", 5)
    p.path("M1194,240 V-6 Q1194,-18 1210,-20 H1412 L1404,14 H1392 V240Z", f, 9); p.path("M1190,-4 Q1194,-22 1214,-24 H1412 L1408,2 H1192Z", "INK", 5)
    for a, b in ((1228, 1296), (1306, 1372)): p.glass(a, 38, b, 106, 5, 6)
    _frame(p, 1210, 124, 1378, 222, "WHITE", 4); p.text(1294, 190, "60007", 50, "YELLOW"); steps(p, 1356, 246, 36); p.rect(1400, 110, 1440, 262, "INK", 3)
    M.tender8(p, 1440, 2190, f, "WHITE")
    if T.FOLLOW: coach(p, 2260, "RED", "IVORY")
    return "".join(p.o)

def repton():
    p = Pen(); p.rail(-30, 5200); f, ln = "GREEN", "YELLOW"; lead, drv, r = (125, 345), (560, 865), 100
    p.path("M36,246 H190 L236,204 H1080 V300 H36Z", "INK", 6)
    boiler(p, 410, 960, 20, 196, f, ln, (420, 580, 740, 900), None, 10); smokebox(p, 196, 416, 16, 200)
    chimney(p, 300, 88, -26, 16); dome(p, 660, 92, 16, 34, f); valves(p, 890, 10)
    splash(p, drv, r, 200, f, ln); footplate(p, 0, 1090, 198, "BAND", 16, (170, 236))
    for x in lead: wheel(p, x, 47, f, 10)
    drivers(p, drv, r, f, 15); cylinder(p, 184, 306, 288, drv[0], r, f, ln, 38); coupling(p, drv, r, 11)
    p.path("M190,196 V60 Q192,40 214,40 H372 V196Z", f, 9); _curve(p, "M208,184 V66 Q210,56 220,56 H356 V184Z", ln, 4)            # smoke plate
    arc_name(p, 560, r); buffer(p); lamp(p, 212)
    cab(p, 950, 1090, -4, 240, f, ln, "926", "YELLOW", 50, wins="square"); steps(p, 1046)
    tender(p, 1140, 1790, f, ln, f, "SOUTHERN", "YELLOW", 62, size=64)
    if T.FOLLOW: coach(p, 1860, "RED", "IVORY")
    return "".join(p.o)

def bahamas():
    p = Pen(); p.rail(-30, 5200); f, ln = "GREEN", "ORANGE"; lead, drv, r = (120, 312), (490, 714, 962), 103
    p.path("M36,246 H190 L236,200 H1180 V262 H1090 L1050,304 H84 L36,300Z", "INK", 6)
    p.path("M400,16 L780,0 V206 H400Z", f, 9); p.path("M780,-4 H1010 V236 H840 L800,196 H780Z", f, 9); smokebox(p, 186, 406, 10, 196)
    for x in (412, 580, 788): p.line(x, 20 if x < 500 else 8, x, 192, 5, ln)
    chimney(p, 292, 118, -26, 10); p.path("M620,6 Q622,-22 650,-22 H700 Q726,-22 728,2Z", f, 7); valves(p, 900, -4)                     # a wide double chimney
    splash(p, drv, r, 200, f, ln); footplate(p, 0, 1180, 198, "BAND", 16, (170, 236))
    for x in lead: wheel(p, x, 50, f, 10)
    drivers(p, drv, r, f, 16); M.motion(p, (174, 296), drv, r, f, ln); arc_name(p, 490, r)
    buffer(p); lamp(p, 212); cab(p, 1010, 1170, -10, 240, f, ln, "45596", "IVORY", 40, wins="square"); steps(p, 1126)
    tender(p, 1220, 1960, f, ln, f, None)
    if T.FOLLOW: coach(p, 2030, "RED", "IVORY")
    return "".join(p.o)

def city_of_wells():
    """The flat-sided casing gives the nickname Spam Can."""
    p = Pen(); p.rail(-30, 5200); f = "GREEN"; lead, drv, trail, r = (125, 315), (480, 704, 928), 1190, 94
    p.path("M36,248 H190 L230,214 H1380 V262 H1290 L1230,306 H1040 L1000,320 H84 L36,300Z", "INK", 6)
    p.path("M150,226 V26 Q152,-14 200,-18 H1200 V232 H150Z", f, 9); p.path("M150,226 V26 Q152,-14 200,-18 H250 V226Z", "INK", 9)
    for y in (66, 196): p.line(256, y, 1196, y, 6, "ORANGE")
    for y in (74, 188): p.line(256, y, 1196, y, 5, "YELLOW")
    for x in (470, 720, 960): p.line(x, -12, x, 60, 4, "BAND"); p.line(x, 202, x, 226, 4, "BAND")
    p.rect(330, -30, 420, -16, "BAND", 4, 6); valves(p, 760, -18); plate(p, 560, 100, 830, 136, "CITY OF WELLS", "RED", "YELLOW", 24); p.path("M668,140 H722 V166 Q716,182 695,188 Q674,182 668,166Z", "YELLOW", 5)
    p.path("M128,232 Q170,230 190,214 H1380 V230 H200 Q180,250 128,250 H34 V234Z", "BAND", 6)
    for x in lead: M.wheel(p, x, 47, f, 6)
    wheel(p, trail, 47, f, 6)
    for x in drv:                                                                            # wheels with holes, not spokes
        c = 384-r; p.circ(x, c, r, "INK"); p.circ(x, c, r-4, "ROOF"); p.circ(x, c, r-10, "INK"); p.circ(x, c, r-15, f)
        import math
        for i in range(10): p.circ(x+(r-34)*math.cos(i*.6283), c+(r-34)*math.sin(i*.6283), 12, "INK")
        p.circ(x, c, 22, f, 5); p.circ(x, c, 9, "SHINE", 3)
    cylinder(p, 188, 312, 290, drv[1], r, f, None, 36); coupling(p, drv, r, 11); buffer(p); lamp(p, 210)
    p.path("M1196,240 V-6 Q1198,-26 1220,-28 H1380 V240Z", f, 9); p.path("M1190,-4 Q1194,-28 1216,-30 H1396 L1390,-6Z", "INK", 5)
    for a, b in ((1218, 1282), (1292, 1360)): p.glass(a, 30, b, 92, 5, 6)
    p.text(1288, 162, "34092", 46, "YELLOW"); steps(p, 1336)
    tender(p, 1430, 2080, f, "ORANGE", f, None, r=48, top=40)
    if T.FOLLOW: coach(p, 2150, "RED", "IVORY")
    return "".join(p.o)

def s15():
    p = Pen(); p.rail(-30, 5200); f, ln = "BAND", "GREEN"; lead, drv, r = (130, 358), (540, 754, 980), 85
    p.path("M36,246 H190 L236,206 H1200 V262 H1100 L1060,300 H84 L36,300Z", "INK", 6)
    boiler(p, 420, 1040, 16, 204, f, ln, (430, 590, 750, 910), "SHINE", 12); smokebox(p, 196, 426, 14, 200)
    chimney(p, 306, 88, -32, 14); dome(p, 640, 98, 16, 38, f); valves(p, 960, 12)
    footplate(p, 0, 1200, 200, "BAND", 16, (170, 236)); splash(p, drv, r, 202, f, ln)
    for x in lead: wheel(p, x, 54, "SHINE", 10)
    drivers(p, drv, r, "SHINE", 14); M.motion(p, (190, 318), drv, r, f, ln)
    p.path("M196,198 V66 Q198,42 222,42 H372 V198Z", f, 9); _curve(p, "M212,184 V72 Q214,58 226,58 H356 V184Z", ln, 4)
    buffer(p); lamp(p, 212); cab(p, 1040, 1200, -4, 240, f, ln, "506", "YELLOW", 54, wins="one", open_=True); steps(p, 1156)
    tender(p, 1250, 2020, f, ln, "SHINE", "SOUTHERN", "YELLOW", 54, 4, size=64)
    if T.FOLLOW: coach(p, 2090, "GREEN", "GREEN")
    return "".join(p.o)

def eight_f():
    p = Pen(); p.rail(-30, 5200); f = "BAND"; W = (380, 556, 742, 918); r = 72
    p.path("M36,246 H190 L236,200 H1140 V262 H1070 L1040,300 H84 L36,300Z", "INK", 6)
    p.path("M390,18 L780,4 V212 H390Z", f, 9); p.path("M780,2 H980 V236 H830 L800,200 H780Z", f, 9); smokebox(p, 186, 396, 14, 200)
    for x in (402, 560, 788): p.line(x, 24 if x < 500 else 10, x, 200, 5, "INK")
    chimney(p, 288, 84, -24, 14); p.path("M590,10 Q592,-16 618,-16 H664 Q690,-16 692,8Z", f, 7); valves(p, 880, 2); p.line(410, 66, 976, 54, 5, "SHINE")
    p.path("M150,236 L196,196 H1140 V212 H204 L160,250 H34 V236Z", "BAND", 6)
    wheel(p, 120, 50, "SHINE", 10); drivers(p, W, r, "SHINE", 12); M.motion(p, (166, 290), W, r, f, "SHINE")
    buffer(p); lamp(p, 212); cab(p, 980, 1130, -8, 240, f, None, "48305", "WHITE", 40, wins="square"); steps(p, 1088)
    tender(p, 1180, 1900, f, None, "SHINE", None)
    if T.FOLLOW:
        for x in (1970, 2500, 3030, 3560):                                                      # coal wagons
            p.link(x-50, x+20)
            p.path(f"M{x+10},276 H{x+490} V302 H{x+10}Z", "INK")
            for c in (x+110, x+390): wheel(p, c, 48, "SHINE", 8)
            coal(p, x+20, x+480, 118, 44); p.rect(x, 114, x+500, 280, "RED" if x % 1060 else "STEEL", 4, 9)
            for q in range(4): p.line(x+100+q*100, 122, x+100+q*100, 272, 5)
    return "".join(p.o)

def b12():
    p = Pen(); p.rail(-30, 5200); f, ln = "LEAF", "WHITE"; lead, drv, r = (130, 330), (520, 733, 946), 98
    p.path("M36,246 H190 L236,206 H1130 V300 H36Z", "INK", 6)
    boiler(p, 420, 1000, 18, 200, f, ln, (430, 600, 770, 930), "ROOF", 14); smokebox(p, 190, 426, 14, 200)
    chimney(p, 304, 90, -26, 14); p.path("M650,18 Q652,-14 690,-14 H716 Q752,-14 754,16Z", f, 7); valves(p, 900, 14)
    footplate(p, 0, 1140, 204, "BAND", 16, (170, 238))
    for x in lead: wheel(p, x, 48, f, 10)
    drivers(p, drv, r, f, 15); splash(p, drv, r, 212, f, ln); coupling(p, drv, r, 11); buffer(p); lamp(p, 212)
    cab(p, 1000, 1140, -2, 240, f, ln, "8572", "YELLOW", 48, wins="square"); steps(p, 1096)
    tender(p, 1190, 1830, f, ln, f, "L N E R", "YELLOW", 60, size=76)
    if T.FOLLOW: coach(p, 1900, "UMBER", "UMBER")
    return "".join(p.o)

def fire_fly():
    """A very old engine: one very large wheel on each side, and no roof for the driver."""
    p = Pen(); p.rail(-30, 5200); f = "UMBER"; r = 107
    smokebox(p, 110, 256, 70, 262); boiler(p, 252, 680, 82, 238, "UMBER", "YELLOW", (262, 380, 500, 620))
    chimney(p, 184, 76, -96, 70); p.rect(140, -106, 228, -92, "ORANGE", 5, 6)
    for y in (112, 142, 172, 202): p.line(262, y, 676, y, 3, "INK")                                 # wood around the boiler
    p.path("M676,254 V70 H700 Q706,-20 786,-26 Q866,-20 872,70 H892 V254Z", "YELLOW", 9); p.rect(770, -50, 802, -24, "YELLOW", 5, 6); dome(p, 380, 58, 84, 48, "YELLOW")
    p.path("M36,248 H980 V300 H870 L840,322 H740 L710,300 H610 L580,322 H380 L350,300 H250 L220,322 H110 L84,300 H36Z", f, 7)
    for x in (165, 790): wheel(p, x, 61, "UMBER", 10)
    wheel(p, 480, r, "UMBER", 18)
    for x in (165, 480, 790): y = 323 if x != 480 else 277; p.rect(x-24, y-22, x+24, y+22, "STEEL", 5, 6); p.circ(x, y, 9, "YELLOW", 4)
    p.path("M36,238 H352 V254 H36Z", f, 6); p.path("M608,238 H980 V254 H608Z", f, 6); p.path("M362,238 A128,128 0 0 1 598,238", "none", 6); _curve(p, "M366,232 A126,126 0 0 1 594,232", "YELLOW", 9)
    p.line(900, 240, 900, 120, 7); p.line(972, 240, 972, 120, 7); p.line(894, 120, 978, 120, 8, "YELLOW")                       # only a rail for the driver
    buffer(p); lamp(p, 212)
    p.path("M1010,262 H1560 V312 H1010Z", f, 6); p.link(970, 1020, 284)
    for x in (1110, 1285, 1460): wheel(p, x, 61, "UMBER", 10); p.rect(x-20, 296, x+20, 336, "STEEL", 5, 5)
    coal(p, 1060, 1520, 126, 50); p.path("M1010,266 V120 H1560 V266Z", "FOREST", 9); _frame(p, 1032, 142, 1538, 246, "ORANGE", 5, 10); rear(p, 1560)
    if T.FOLLOW:                                                                                # an open coach of the same years
        p.path("M1650,270 H2600 V300 H1650Z", "INK"); p.link(1590, 1660, 280); p.link(2630, 2680, 280)
        for x in (1790, 2125, 2460): wheel(p, x, 61, "GREEN", 10)
        p.rect(1640, 150, 2610, 276, "GREEN", 4, 9)
        for x in range(1700, 2600, 110): p.line(x, 158, x, 268, 5)
        p.rect(1640, 138, 2610, 154, "UMBER", 3, 6); rear(p, 2612)
    return "".join(p.o)

def steam_elephant():
    p = Pen(); p.rail(-30, 5200); W = (330, 520, 710); r = 62
    p.path("M90,262 H1010 V300 H90Z", "UMBER", 7)
    p.path("M250,250 V104 Q252,90 266,90 H790 Q804,90 804,104 V250Z", "BAND", 9)                        # boiler covered with wood
    for y in (116, 142, 168, 194, 220): p.line(262, y, 794, y, 4, "INK")
    for x in (300, 470, 620, 760): p.line(x, 94, x, 246, 7, "SHINE")
    p.path("M150,256 V56 H256 V256Z", "INK", 8); p.path("M168,56 L182,-196 H226 L240,56Z", "BAND", 8); p.rect(172, -206, 236, -190, "INK", 4, 6)          # very high chimney
    for x in (420, 640):
        p.rect(x-34, 26, x+34, 92, "STEEL", 6, 8); p.line(x, 26, x, -70, 10); p.line(x-96, -70, x+96, -70, 12)
        for s in (-92, 92): p.line(x+s, -70, x+s*.98, 300, 7, "INK")
    for x in (324, 736): p.line(x, 90, x, -96, 6)
    p.line(324, -96, 736, -96, 7)
    for x in W: wheel(p, x, r, "STEEL", 8)
    for x in W: p.circ(x, 322, 11, "SHINE", 5)
    p.path("M830,262 V232 H1010 V262Z", "UMBER", 6); p.line(996, 232, 996, 130, 7); p.line(840, 130, 1000, 130, 7); p.line(840, 130, 840, 232, 7)
    p.rect(60, 264, 92, 300, "UMBER", 3, 6); p.rect(1010, 274, 1050, 290, "STEEL", 3, 5)
    if T.FOLLOW:
        for x in range(1070, 5200, 570):                                                                # wooden coal wagons
            p.link(x-96, x+28, 282)
            for c in (x+130, x+370): wheel(p, c, 52, "STEEL", 8)
            p.rect(x+20, 266, x+480, 296, "UMBER", 3, 6); coal(p, x+20, x+480, 96, 48); p.path(f"M{x},92 H{x+500} L{x+420},270 H{x+80}Z", "BAND", 9)
            for y in (134, 178, 222): p.line(x+20+(y-92)*.4, y, x+480-(y-92)*.4, y, 4, "INK")
    return "".join(p.o)

def caley_goods():
    p = Pen(); p.rail(-30, 5200); f, ln = "BLUE", "WHITE"; W = (205, 445, 700); r = 76
    p.path("M36,246 H930 V302 H36Z", "RED", 6)
    boiler(p, 270, 770, 40, 222, f, ln, (280, 440, 600), None, 40); smokebox(p, 120, 276, 34, 240)
    chimney(p, 198, 78, -26, 34); dome(p, 500, 102, 42, 62, f); valves(p, 700, 40)
    drivers(p, W, r, f, 12); splash(p, W, r, 236, f, ln); footplate(p, 34, 930, 234, "UMBER"); coupling(p, W, r); buffer(p); lamp(p, 200)
    cab(p, 770, 926, 2, 238, f, ln, None, roof="WHITE", wins="round", arch=16, open_=True); p.circ(812, 178, 40, "RED", 5); p.text(812, 191, "828", 38, "YELLOW"); steps(p, 884)
    tender(p, 974, 1560, f, ln, f, "C  R", "YELLOW", 62, size=84, top=66, frame="RED")
    if T.FOLLOW: old_coach(p, 1630, "RED")
    return "".join(p.o)

def slieve_gullion():
    p = Pen(); p.rail(-30, 5200); f, ln = "SKY", "WHITE"; lead, drv, r = (125, 315), (540, 830), 100
    p.path("M36,246 H1040 V302 H36Z", "RED", 6)
    boiler(p, 400, 900, 26, 210, f, ln, (410, 560, 720), None, 24); smokebox(p, 186, 406, 22, 236)
    chimney(p, 296, 86, -26, 22); dome(p, 610, 104, 28, 52, f); valves(p, 830, 24)
    for x in lead: wheel(p, x, 47, f, 10)
    drivers(p, drv, r, f, 15); splash(p, drv, r, 224, f, ln); footplate(p, 34, 1040, 222, "BAND"); coupling(p, drv, r, 11); arc_name(p, 540, r)
    buffer(p); lamp(p, 194); cab(p, 900, 1040, -4, 236, f, ln, "171", "YELLOW", 52, wins="one", arch=12, open_=False); steps(p, 996)
    tender(p, 1090, 1720, f, ln, f, "G  N", "YELLOW", 62, size=90, frame="RED")
    if T.FOLLOW: old_coach(p, 1790, "UMBER")
    return "".join(p.o)

def small(fn, top):
    """The same drawing, smaller, with the wheels on the rail: the highest part (y = top) is then below the edge of the cut-out."""
    s = round(414/(384-top), 3)
    def shapes():
        rail, rest = fn().split("/>", 1)
        return f'{rail}/><g transform="translate(0,{384*(1-s):.2f}) scale({s})">{rest}</g>'
    return shapes, s
def cut(fn, top, title, bg, ink, portrait, landscape, x0, x1):
    shapes, s = small(fn, top); return shapes, title, bg, ink, portrait, landscape, round(x0*s), round(x1*s)

# folder: (function, title, background ink, title ink, portrait (scale, x), landscape (scale, x), cut-out x0, x1)
P = (1.32, 84)
TRAINS = {
    "talyllyn-no1":             cut(talyllyn, -58, "Talyllyn",    "YELLOW", "INK",   P, (1.10, 90), -14, 1066),
    "ffestiniog-fairlie":       cut(double_fairlie, -58, "Ffestiniog",  "IVORY",  "INK",   (0.68, 40), (0.93, 57), 21, 1845),
    "welsh-highland-garratt":   cut(garratt, -44, "Garratt",     "CREAM",  "INK",   P, (0.68, 70), 10, 2560),
    "snowdon-wyddfa":           cut(snowdon, -62, "Snowdon",     "PASTEL", "INK",   P, (1.10, 90), 30, 1064),
    "rheidol-prince-of-wales":  cut(rheidol, -56, "Rheidol",     "IVORY", "INK",   P, (1.10, 90), -14, 1200),
    "welshpool-the-earl":       cut(the_earl, -58, "Welshpool",   "CREAM",  "INK",   P, (1.10, 90), -14, 1050),
    "bala-maid-marian":         cut(maid_marian, -62, "Bala Lake",   "PALE",   "INK",   P, (1.10, 90), -14, 934),
    "romney-green-goddess":     (green_goddess,  "Goddess",     "RED",    "WHITE", P, (0.80, 70), -14, 2080),
    "lynton-lyn":               cut(lyn, -64, "Lynton",      "CREAM",  "INK",   P, (1.10, 90), -14, 1210),
    "leighton-chaloner":        cut(chaloner, -132, "Chaloner",    "YELLOW", "INK",   (1.32, 84), (1.10, 90), -14, 890),
    "moors-sir-nigel-gresley":  (a4,             "Gresley",     "ORANGE", "INK",   P, (0.78, 70), -14, 2230),
    "moors-repton":             (repton,         "Repton",      "YELLOW", "INK",   P, (0.88, 70), -14, 1830),
    "severn-hagley-hall":       (hagley_hall,    "Severn",      "IVORY",  "INK",   P, (0.86, 70), -14, 1920),
    "somerset-odney-manor":     (odney_manor,    "Odney",       "CREAM",  "INK",   P, (0.86, 70), -14, 1920),
    "worth-valley-5775":        (pannier,        "Keighley",    "PASTEL", "INK",   P, (1.10, 90), -14, 994),
    "worth-valley-bahamas":     (bahamas,        "Bahamas",     "YELLOW", "INK",   P, (0.84, 70), -14, 2000),
    "east-lancs-city-of-wells": (city_of_wells,  "Wells",       "IVORY",  "INK",   P, (0.80, 70), -14, 2120),
    "dartmouth-goliath":        (goliath,        "Goliath",     "YELLOW", "INK",   P, (1.10, 90), -14, 1290),
    "swanage-m7":               (m7,             "Swanage",     "ORANGE", "INK", P, (1.10, 90), -14, 1064),
    "wight-calbourne":          (calbourne,      "Calbourne",   "CREAM",  "INK",   P, (1.10, 90), -14, 954),
    "bluebell-323":             (bluebell,       "Bluebell",    "IVORY",  "INK",   (1.33, 62), (1.30, 100), -14, 746),
    "watercress-506":           (s15,            "Watercress",  "YELLOW", "INK",   P, (0.84, 70), -14, 2060),
    "great-central-48305":      (eight_f,        "Loughborough", "IVORY", "INK",   P, (0.86, 70), -14, 1940),
    "north-norfolk-b12":        (b12,            "Norfolk",     "IVORY",  "INK", P, (0.88, 70), -14, 1870),
    "didcot-fire-fly":          cut(fire_fly, -110, "Fire Fly",    "PASTEL", "INK",   P, (1.00, 90), -14, 1614),
    "beamish-steam-elephant":   cut(steam_elephant, -210, "Elephant",    "YELLOW", "INK",   P, (1.05, 90), 40, 1060),
    "strathspey-828":           (caley_goods,    "Strathspey",  "CREAM",  "INK",   P, (0.98, 80), -14, 1600),
    "boness-419":               (caley_tank,     "Bo’ness",     "YELLOW", "INK",   P, (1.10, 90), -14, 1094),
    "slieve-gullion":           (slieve_gullion, "Slieve Gullion", "YELLOW", "INK", P, (0.90, 70), -14, 1760),
}
TOYS = {}                       # a steam engine has no toy picture: it is never in the departure list
STRIPS = tuple(TRAINS)
