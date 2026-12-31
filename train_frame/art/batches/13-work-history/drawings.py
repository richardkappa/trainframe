"""Batch 13: old and special work trains. They are never in a timetable, so they have no class."""
import importlib.util, math, os
import trains as T
from trainart import C, Pen

# Shared parts: buffers, slats and doors are in batch 10; railings, workers and the Windhoff cab are in batch 12.
def _load(batch):
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", batch, "drawings.py")
    spec = importlib.util.spec_from_file_location("parts_"+batch.replace("-", "_"), path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
W, V = _load("10-freight-service"), _load("12-work")
buffers, slats, bars, cab_door = W.buffers, W.slats, W.bars, W.cab_door
cable, railing, worker = V.cable, V.railing, V.worker

def wheel(p, x, r, f="STEEL", spokes=0):
    """One wheel on the rail. With spokes, f is the colour of the spokes."""
    y = 384-r; p.circ(x, y, r, "INK")
    if not spokes: p.circ(x, y, r-10, f); p.circ(x, y, r-17, "INK"); p.circ(x, y, 8, "SHINE"); return
    p.circ(x, y, r-9, "BAND")
    for i in range(spokes):
        a = math.pi*(2*i/spokes+.12); p.line(x, y, x+(r-11)*math.cos(a), y+(r-11)*math.sin(a), 7, f)
    p.circ(x, y, 10, f, 4)

def puff(p, x, y, r, f="WHITE"):
    """A cloud of steam, snow or dust."""
    p.path(f"M{x-r},{y+r*.5:.0f} Q{x-r*1.5:.0f},{y-r*.4:.0f} {x-r*.6:.0f},{y-r*.5:.0f} Q{x-r*.2:.0f},{y-r*1.3:.0f} {x+r*.5:.0f},{y-r*.7:.0f} "
           f"Q{x+r*1.5:.0f},{y-r*.6:.0f} {x+r*1.1:.0f},{y+r*.4:.0f} Q{x+r*.6:.0f},{y+r:.0f} {x},{y+r*.7:.0f} Q{x-r*.6:.0f},{y+r:.0f} {x-r},{y+r*.5:.0f}Z", f, 5)

# ---- Travelling Post Office -------------------------------------------------------------------------
def mail_coach(p, x, net):
    """A red coach with small high windows. net: the sorting coach, with the net and the arms for mail bags."""
    p.bogie(x+210, x+470); p.bogie(x+1550, x+1810); p.box(x+720, x+940, 344, "panels"); p.box(x+970, x+1160, 344, "vent")
    c = f"M{x+44},278 V62 Q{x+48},18 {x+104},16 H{x+1916} Q{x+1972},18 {x+1976},62 V278Z"
    p.path(c, "RED", 12); p.clip(c); p.rect(x, 0, x+2020, 52, "STEEL"); p.unclip()
    p.line(x+46, 52, x+1974, 52, 5); p.path(c, w=9)
    for y in (238, 250): p.line(x+52, y, x+1968, y, 5, "YELLOW")
    for a in (300, 760, 1240, 1700): p.rect(x+a, 4, x+a+70, 18, "STEEL", 3, 5)
    p.rect(x+84, 74, x+146, 264, "RED", 4, 5); p.glass(x+98, 90, x+132, 150, 4, 5)                                      # door of the guard
    if not net:
        for a in (360, 940, 1520):                                                                                       # sliding doors of the van with the bags
            p.rect(x+a, 66, x+a+230, 268, "RED", 3, 6); p.line(x+a+115, 70, x+a+115, 264, 5); p.glass(x+a+36, 86, x+a+84, 118, 4, 5); p.glass(x+a+146, 86, x+a+194, 118, 4, 5)
        return
    for a in (1010, 1150, 1290, 1430): p.glass(x+a, 74, x+a+92, 104, 4, 5)                                               # small windows, high up
    p.rect(x+216, 128, x+316, 218, "YELLOW", 5, 6); p.rect(x+230, 164, x+302, 184, "INK", 3)                             # letter box, and a letter that goes in
    p.path(f"M{x+240},174 V120 H{x+292} V174Z", "WHITE", 5); p.path(f"M{x+240},122 L{x+266},146 L{x+292},122", w=4); p.path(f"M{x+230},174 H{x+302} V184 H{x+230}Z", "INK")
    p.rect(x+1620, 66, x+1850, 268, "RED", 3, 6); p.glass(x+1656, 86, x+1704, 118, 4, 5); p.line(x+1826, 150, x+1826, 180, 5)
    p.rect(x+760, 66, x+940, 268, "BAND", 3, 7)                                                                          # open door, with a person who sorts
    p.rect(x+776, 82, x+924, 170, "CREAM", 2, 5)
    for a in (812, 850, 888): p.line(x+a, 84, x+a, 168, 4)
    for y in (110, 140): p.line(x+778, y, x+922, y, 4)
    for a, y in ((784, 96), (822, 126), (860, 96), (894, 126), (784, 154), (860, 154)): p.rect(x+a, y, x+a+22, y+11, "WHITE", 1, 3)
    p.rect(x+826, 186, x+874, 266, "NAVY", 8, 5); p.circ(x+850, 164, 22, "IVORY", 5); p.path(f"M{x+826},158 Q{x+830},134 {x+850},134 Q{x+872},134 {x+874},158Z", "NAVY", 5)
    p.path(f"M{x+832},206 L{x+800},190", w=14); p.rect(x+776, 178, x+806, 198, "WHITE", 1, 4)
    # the net that catches the bags: ropes in a strong frame
    n = f"M{x+430},86 L{x+700},60 V262 H{x+450}Z"
    p.path(n, "ROOF", 11); p.clip(n)
    for i in range(-8, 14): p.line(x+400+i*34, 50, x+400+i*34+230, 280, 4.5); p.line(x+400+i*34+230, 50, x+400+i*34, 280, 4.5)
    p.unclip(); p.path(n, w=10); p.path(n, w=3)

def bag(p, x, y):
    p.path(f"M{x-22},{y} Q{x-42},{y+74} {x-26},{y+88} H{x+26} Q{x+42},{y+74} {x+22},{y}Z", "UMBER", 6); p.rect(x-24, y-8, x+24, y+10, "ORANGE", 3, 5)
    for a in (y+36, y+62): p.line(x-28, a, x+28, a, 6, "ORANGE")

def mail_train():
    """The last coach comes first, because it does the work. The engine is at the other end."""
    p = Pen(); p.rail(); buffers(p, 0); mail_coach(p, 0, True)
    p.rect(26, 80, 48, 266, "BAND", 3, 6); p.rect(8, 196, 36, 240, "WHITE", 4, 5); p.circ(20, 218, 8, "RED", 3)                    # end door and tail lamp
    for a in (1080, 1330):                                                                                                       # arms that hold a bag outside the coach
        p.path(f"M{a-60},150 H{a} V168", w=15); p.line(a-56, 150, a-2, 150, 5, "SHINE"); p.line(a-60, 128, a-60, 206, 13); bag(p, a, 172)
    if T.FOLLOW:
        for x in (2026, 4052): p.rect(x-44, 66, x+38, 268, "STEEL", 2, 6); mail_coach(p, x, x > 4000)
    return "".join(p.o)

# ---- Mail Rail, under London --------------------------------------------------------------------------
def mail_motor(p, x, back=False):
    """The small electric engine at each end. There is no driver, so there is no cab."""
    g = len(p.o)
    for a in (110, 330): wheel(p, a, 60)
    p.path("M20,256 H424 V318 H400 L384,340 H56 L40,318 H20Z", "BAND", 9); p.rect(6, 274, 74, 318, "YELLOW", 4, 8)
    p.rect(150, 280, 290, 336, "STEEL", 6, 7); p.circ(220, 308, 14, "SHINE", 5)
    b = "M34,258 L48,82 Q52,56 82,52 L372,44 Q402,44 408,70 L424,258Z"
    p.path(b, "RED", 12); p.line(50, 88, 408, 82, 5)
    p.rect(186, 104, 370, 214, "STEEL", 6, 7)
    for a in range(206, 364, 21): p.line(a, 116, a, 202, 7)
    p.rect(92, 112, 134, 150, "INK", 6, 5); p.circ(80, 232, 13, "WHITE", 5); p.circ(116, 232, 13, "RED", 5)
    p.circ(396, 236, 28, "RED", 8); p.circ(396, 236, 8, "INK")                                                             # hand wheel of the brake
    s = "".join(p.o[g:]); del p.o[g:]
    p.o.append(f'<g transform="translate({x+444 if back else x},0){" scale(-1,1)" if back else ""}">{s}</g>')

def mail_box(p, x, n=1):
    """A container full of bags and letters."""
    for a, y, f in ((50, 86, "ROOF"), (116, 70, "WHITE"), (182, 88, "ROOF"), (238, 74, "WHITE")):
        p.path(f"M{x+a-42},150 Q{x+a-46},{y+20} {x+a-10},{y+8} L{x+a-16},{y-10} H{x+a+16} L{x+a+10},{y+8} Q{x+a+46},{y+20} {x+a+42},150Z", f, 6)
    p.path(f"M{x},122 H{x+290} L{x+278},220 H{x+12}Z", "ROOF", 9)
    p.rect(x+100, 142, x+190, 198, "WHITE", 3, 5); p.path(f"M{x+100},144 L{x+145},176 L{x+190},144", w=5)                         # an envelope

def mail_wagon(p, x, boxes=3):
    end = x+60+boxes*310; p.link(x-60, x-10, 299); p.link(end+10, end+70, 299)
    p.rect(x-30, 292, end+30, 306, "BAND", 3, 6)
    for a in (x+150, end-150): wheel(p, a, 48)
    for i in range(boxes): mail_box(p, x+40+i*310)
    p.path(f"M{x},196 H{end} V286 H{end-250} L{end-280},316 H{x+280} L{x+250},286 H{x}Z", "RED", 10)
    p.rect(x-6, 188, end+6, 206, "RED", 3, 7)
    for a in range(x+70, end-40, 155): p.line(a, 212, a, 276, 5)
    p.path(f"M{x+94},286 H{x+206} L{x+190},306 H{x+110}Z", "BAND", 5); p.path(f"M{end-206},286 H{end-94} L{end-110},306 H{end-190}Z", "BAND", 5)
    return end

def mail_rail():
    """Two times as large as the other drawings: the real train is very small."""
    p = Pen(); p.rail(); mail_motor(p, 0)
    end = mail_wagon(p, 470); mail_motor(p, end+26, True)
    if T.FOLLOW:
        x = end+560; mail_motor(p, x); e = mail_wagon(p, x+470); mail_motor(p, e+26, True)
    return "".join(p.o)

# ---- steam breakdown crane --------------------------------------------------------------------------------
def steam_crane():
    """In travelling order: the arm lies on its own wagon, which goes in front."""
    p = Pen(); p.rail(); buffers(p, 0)
    # wagon below the arm, with tool boxes
    p.bogie(150, 310, 44); p.bogie(760, 920, 44); p.path("M44,262 H1030 V292 H44Z", "BAND", 8)
    for a in (420, 560): p.rect(a, 210, a+126, 264, "RED", 3, 7); p.line(a+50, 232, a+76, 232, 6)
    p.path("M270,262 L300,176 H350 L380,262Z", "STEEL", 8); p.rect(278, 164, 372, 182, "UMBER", 3, 6)
    p.path("M70,262 V222 M190,262 V222 M60,222 H200", w=9)
    # small wagons that carry a part of the weight
    for m in (1160, 2150):
        for a in (m-62, m+62): wheel(p, a, 42)
        p.path(f"M{m-120},270 H{m+120} V304 H{m-120}Z", "STEEL", 8); p.circ(m, 256, 24, "RED", 7); p.circ(m, 256, 7, "INK")
    # the heavy crane wagon with four axles, and the legs
    for a in (1370, 1500, 1810, 1940): wheel(p, a, 48)
    p.path("M1270,250 H2040 V306 H1990 L1960,330 H1350 L1320,306 H1270Z", "BAND", 9)
    for a in (1300, 1625, 1950): p.rect(a, 262, a+60, 296, "RED", 3, 6)
    p.rect(1470, 222, 1850, 252, "STEEL", 6, 8)
    # the arm: two strong plates with holes, and a bend at the end
    arm = "M96,216 L70,176 L148,66 Q170,34 214,36 L1540,150 L1530,214 L300,142 Q250,140 226,166 L178,222Z"
    p.path(arm, "RED", 12)
    for i in range(9):
        a = 330+i*130; y = 90+(a-330)*.082; p.path(f"M{a},{y+36:.0f} L{a+34},{y-22+i:.0f} H{a+58} L{a+92},{y+42:.0f}Z", "BAND", 5)
    p.circ(150, 128, 38, "BAND", 8); p.circ(150, 128, 13, "SHINE", 5); p.circ(206, 76, 20, "BAND", 6)
    p.path("M118,150 V206", w=8); p.path("M182,150 V200", w=8); p.rect(112, 200, 190, 236, "YELLOW", 6, 8)                          # hook block, tied to the wagon
    p.path("M150,236 V252 Q150,276 172,272 Q190,266 182,250", w=13)
    cable(p, "M214,60 L1450,30", "ROOF", 12); cable(p, "M170,60 L1450,14", "ROOF", 12)                                           # ropes
    # the part that turns: winch, gears, engine, boiler and a roof
    p.path("M1410,226 V120 L1440,8 H1500 L1530,120 V226Z", "RED", 9); p.circ(1462, 22, 26, "BAND", 7)
    p.path("M1500,226 V104 H2050 L2110,150 V226Z", "RED", 11)
    for x, y, r in ((1590, 146, 62), (1712, 168, 42)):
        p.circ(x, y, r, "STEEL", 8); p.circ(x, y, r-18, "BAND", 5)
        for i in range(6): a = i*math.pi/3; p.line(x, y, x+(r-14)*math.cos(a), y+(r-14)*math.sin(a), 7, "SHINE")
        p.circ(x, y, 10, "YELLOW", 4)
    p.rect(1772, 160, 1850, 204, "STEEL", 8, 7); p.line(1770, 182, 1716, 168, 11, "ROOF")                                              # cylinder
    p.rect(1900, 26, 2010, 222, "BAND", 14, 9); p.rect(1932, -18, 1978, 30, "BAND", 3, 7); p.rect(1922, -26, 1988, -12, "STEEL", 4, 6)
    for y in (66, 120): p.line(1906, y, 2004, y, 6, "SHINE")
    p.rect(1924, 150, 1986, 192, "ORANGE", 5, 6)                                                                              # boiler with its fire
    p.path("M1520,54 H1880 V72 H1520Z", "BAND", 7)
    for a in (1550, 1856): p.line(a, 74, a, 116, 8)
    worker(p, 1790, 160)
    p.rect(2026, 150, 2122, 232, "BAND", 6, 9)                                                                                # the weight at the rear
    p.rect(2290, 268, 2316, 300, "BAND"); buffers(p, 2320, True)
    if T.FOLLOW:
        x = 2360; buffers(p, x-40); p.bogie(x+190, x+370); p.bogie(x+1250, x+1430)
        v = f"M{x},278 V70 Q{x+6},30 {x+60},28 H{x+1560} Q{x+1614},30 {x+1620},70 V278Z"
        p.path(v, "RED", 11); p.clip(v); p.rect(x, 10, x+1620, 62, "ROOF"); p.unclip(); p.line(x+4, 62, x+1616, 62, 5); p.path(v, w=9)
        for a in (90, 330, 1130, 1370): p.glass(x+a, 96, x+a+150, 176, 6, 6)
        for a in (580, 850): p.rect(x+a, 80, x+a+200, 262, "RED", 3, 6); p.line(x+a+100, 84, x+a+100, 258, 5)
    return "".join(p.o)

# ---- hand pump trolley ---------------------------------------------------------------------------------------
def pumper(p, x, s, low, coat):
    """A person who works the handle. s = 1: looks to the right. low: the handle is down."""
    X = lambda v: x+s*v
    hip, sh, head = ((X(-26), 150), (X(30), 82), (X(58), 36)) if low else ((X(-6), 142), (X(4), 58), (X(14), 6))
    for a, ink in ((-20, "NAVY"), (22, "NAVY")):
        d = f"M{hip[0]},{hip[1]} L{X(a+14)},{(hip[1]+236)//2} L{X(a)},236"; p.path(d, w=34); p.o.append(p.o[-1].replace('stroke-width="34"', 'stroke-width="24"').replace(C["INK"], C[ink]))
        p.path(f"M{X(a-14)},246 V230 H{X(a+12)} L{X(a+32)},246Z", "INK", 4)
    d = f"M{hip[0]},{hip[1]} L{sh[0]},{sh[1]}"; p.path(d, w=62); p.o.append(p.o[-1].replace('stroke-width="62"', 'stroke-width="50"').replace(C["INK"], C[coat]))
    hand = (X(132), 146 if low else 40)
    p.circ(head[0], head[1], 25, "IVORY", 6)
    p.path(f"M{head[0]-27},{head[1]-5} Q{head[0]-24},{head[1]-33} {head[0]},{head[1]-33} Q{head[0]+24},{head[1]-33} {head[0]+27},{head[1]-5}Z", "BAND", 5)
    p.path(f"M{head[0]},{head[1]-6} H{head[0]+s*40}", w=9); p.circ(head[0]+s*12, head[1]+5, 4, "INK")
    elbow = (X(84), 128 if low else 92)
    d = f"M{sh[0]},{sh[1]+10} L{elbow[0]},{elbow[1]} L{hand[0]},{hand[1]}"; p.path(d, w=26); p.o.append(p.o[-1].replace('stroke-width="26"', 'stroke-width="16"').replace(C["INK"], C[coat]))
    p.circ(hand[0], hand[1], 12, "IVORY", 5)

def pump_car(p, x, deck="ORANGE", coats=("RED", "SKY"), flip=False):
    """Planks on four wheels, a frame like a tower, and a beam that moves like a seesaw."""
    m = x+330
    for a in (x+130, x+530): wheel(p, a, 62, "ROOF", 8)
    p.path(f"M{m},300 L{x+530},322", w=15); p.path(f"M{m},300 L{x+530},322", w=5); p.circ(m, 298, 34, "STEEL", 7)                          # gear and rod
    for i in range(8): a = i*math.pi/4; p.line(m+34*math.cos(a), 298+34*math.sin(a), m+42*math.cos(a), 298+34*math.sin(a)*1.2, 9)
    p.circ(m, 298, 9, "SHINE", 4)
    p.rect(x+20, 262, x+640, 288, "BAND", 3, 7); p.rect(x, 242, x+660, 266, deck, 4, 8)
    for a in range(x+60, x+650, 60): p.line(a, 246, a, 262, 4)
    pumper(p, x+120, 1, flip, coats[0]); pumper(p, x+540, -1, not flip, coats[1])
    p.path(f"M{m-78},242 L{m-24},96 H{m+24} L{m+78},242 H{m+46} L{m+8},130 H{m-8} L{m-46},242Z", deck, 8); p.rect(m-48, 180, m+48, 198, deck, 2, 6)
    l, r = (146, 40) if flip else (40, 146)
    cable(p, f"M{x+246},{l} L{x+414},{r}", "ROOF", 24)
    for a, y in ((x+250, l), (x+410, r)): p.circ(a, y, 15, "UMBER", 6)
    p.circ(m, 93, 19, "STEEL", 6); p.line(m+6, 112, m+4, 270, 12)

def tool_car(p, x):
    """A flat trolley with tools and wood."""
    for a in (x+100, x+440): wheel(p, a, 48, "ROOF", 8)
    p.rect(x-40, 276, x+580, 290, "BAND", 3, 6); p.rect(x, 256, x+540, 280, "UMBER", 4, 8)
    for i, (a, b) in enumerate(((30, 330), (30, 330), (60, 300))): p.rect(x+a, 232-i*26, x+b, 256-i*26, "ORANGE" if i % 2 else "CREAM", 3, 6)
    p.path(f"M{x+380},252 L{x+396},190 H{x+484} L{x+500},252Z", "STEEL", 7)                                                       # bucket with tools
    for a, b in ((412, 380), (440, 440), (468, 508)): p.line(x+a, 190, x+b, 104, 15); p.line(x+a, 190, x+b, 104, 7, "CREAM")
    p.path(f"M{x+350},110 L{x+372},66 L{x+402},84 L{x+398},116Z", "ROOF", 6); p.rect(x+408, 88, x+474, 114, "STEEL", 4, 6); p.path(f"M{x+484},108 Q{x+520},56 {x+560},92 Q{x+530},84 {x+514},116Z", "ROOF", 6)
    p.rect(x+150, 128, x+196, 180, "YELLOW", 5, 6); p.path(f"M{x+154},126 L{x+162},112 H{x+184} L{x+192},126Z", "RED", 5); p.path(f"M{x+158},112 Q{x+173},84 {x+188},112", w=6)          # lamp

def pump_trolley():
    """One and a half times as large as the other drawings: the real one is very small."""
    p = Pen(); p.rail(-30); pump_car(p, 0)
    if T.FOLLOW:
        p.link(640, 720, 278); p.link(2060, 2140, 278)
        tool_car(p, 740); pump_car(p, 1420, "YELLOW", ("GREEN", "ORANGE"), True); tool_car(p, 2160); pump_car(p, 2840, "RED", ("YELLOW", "SKY"))
    return "".join(p.o)

# ---- rotary snow plough -----------------------------------------------------------------------------------------
def snow_wheel(p, x, y, rx, ry):
    """The large wheel with blades. It is turned a little to us: from the side you cannot see it."""
    e = lambda k, a: (x+rx*k*math.cos(a), y+ry*k*math.sin(a))
    oval = lambda k: f"M{x-rx*k:.0f},{y} A{rx*k:.0f},{ry*k:.0f} 0 1 1 {x+rx*k:.0f},{y} A{rx*k:.0f},{ry*k:.0f} 0 1 1 {x-rx*k:.0f},{y}Z"
    p.path(oval(1), "INK", 8)
    for i in range(12):
        a = i*math.pi/6; q = [e(.2, a-.3), e(.94, a-.1), e(.94, a+.17), e(.2, a+.3)]
        p.path("M"+" L".join(f"{u:.0f},{v:.0f}" for u, v in q)+"Z", "ROOF" if i % 2 else "SHINE", 4)
    p.path(oval(.24), "RED", 7); p.circ(x, y, 7, "YELLOW", 3)

def steam_engine(p, x):
    """A simple black engine that pushes."""
    for a in (420, 570, 720, 870): wheel(p, x+a, 66, "SHINE", 10)
    wheel(p, x+210, 38); p.path(f"M{x+290},316 H{x+870}", w=17); p.line(x+294, 316, x+866, 316, 7, "ROOF"); p.rect(x+240, 268, x+350, 326, "BAND", 8, 8)
    p.path(f"M{x+60},262 H{x+1160} V286 H{x+60}Z", "RED", 7)
    p.path(f"M{x+130},262 V90 Q{x+130},74 {x+146},74 H{x+900} V262Z", "BAND", 11); p.path(f"M{x+110},92 H{x+140} V246 H{x+110} Q{x+92},170 {x+110},92Z", "STEEL", 8)
    for a in (300, 480, 660, 840): p.line(x+a, 80, x+a, 256, 6, "SHINE")
    p.path(f"M{x+176},76 L{x+168},-2 H{x+246} L{x+238},76Z", "BAND", 9); p.rect(x+158, -14, x+256, 4, "STEEL", 4, 7)
    p.path(f"M{x+400},76 V40 Q{x+440},8 {x+480},40 V76Z", "YELLOW", 8); p.path(f"M{x+600},76 V46 Q{x+640},18 {x+680},46 V76Z", "BAND", 8)
    p.rect(x+130, 34, x+160, 72, "YELLOW", 4, 6); p.line(x+260, 116, x+880, 116, 7, "ROOF")
    p.path(f"M{x+880},262 V52 H{x+1160} V262Z", "BAND", 11); p.rect(x+856, 34, x+1190, 56, "RED", 6, 8); p.glass(x+918, 82, x+1010, 160, 4, 7); p.glass(x+1036, 82, x+1126, 160, 4, 7)

def snow_plough():
    p = Pen(); p.rail(); o = 200
    # body on two bogies, with the boiler, the engine of the wheel and the cab above
    p.bogie(o+330, o+490, 44); p.bogie(o+870, o+1030, 44)
    for a in (404, 950): p.path(f"M{o+a-24},292 L{o+a-60},370 H{o+a-20} L{o+a+14},292Z", "RED", 6)                                    # ice cutters
    p.path(f"M{o+190},282 V52 H{o+1130} V282Z", "BAND", 12); p.path(f"M{o+170},56 L{o+200},22 H{o+1120} L{o+1150},56Z", "STEEL", 9)
    for a in range(o+470, o+1120, 54): p.line(a, 66, a, 274, 3.5, "SHINE")
    for a in (214, 304): p.rect(o+a, 74, o+a+76, 152, "RED", 3, 6); p.glass(o+a+12, 86, o+a+64, 140, 3, 5)                                # cab windows
    p.rect(o+560, 78, o+660, 272, "RED", 3, 7); p.glass(o+578, 96, o+642, 166, 3, 5)
    for a in (740, 940): p.rect(o+a, 84, o+a+104, 170, "RED", 3, 6); p.glass(o+a+14, 98, o+a+90, 156, 3, 5)
    p.rect(o+820, -20, o+884, 26, "BAND", 4, 8); p.rect(o+808, -28, o+896, -12, "STEEL", 4, 6)
    p.path(f"M{o+430},22 V2 Q{o+460},-20 {o+490},2 V22Z", "YELLOW", 7); p.rect(o+290, 0, o+346, 24, "YELLOW", 5, 7)
    # the square hood, the wheel and the snow
    p.path(f"M{o+30},352 L{o+190},300 V40 L{o+30},2 Q{o+10},180 {o+30},352Z", "RED", 11)
    p.path(f"M{o+24},4 L{o-96},22 V336 L{o+30},352 Q{o+60},180 {o+24},4Z", "RED", 11)
    snow_wheel(p, o-32, 182, 62, 150)
    p.path(f"M{o+36},4 L{o+58},-28 H{o+124} L{o+130},26Z", "RED", 8)                                                                      # opening at the top
    p.path(f"M{o+64},-22 Q{o-30},-36 {o-150},20 Q{o-200},44 {o-214},78 Q{o-170},60 {o-140},48 Q{o-60},6 {o+112},-20Z", "WHITE", 6)
    for a, y, r in ((-206, 100, 9), (-168, 92, 7), (-196, 136, 7), (-150, 78, 8), (-176, 170, 9), (-206, 200, 7), (-128, 60, 7)): p.circ(o+a, y, r, "WHITE", 4)
    p.path(f"M{o-238},386 Q{o-240},270 {o-200},256 Q{o-176},250 {o-160},266 Q{o-120},268 {o-104},310 Q{o-70},330 {o-30},342 Q{o+40},350 {o+70},386Z", "WHITE", 8)     # deep snow
    p.path(f"M{o-196},292 Q{o-172},282 {o-156},300 M{o-150},340 Q{o-126},330 {o-104},346", w=5)
    # tender with coal and water
    x = o+1190; p.rect(x-60, 270, x+10, 288, "BAND", 0, 5); p.bogie(x+120, x+270, 42); p.bogie(x+470, x+620, 42)
    p.path(f"M{x+60},80 Q{x+150},14 {x+260},44 Q{x+350},2 {x+470},52 L{x+520},84Z", "INK", 6)
    for a, y in ((150, 56), (230, 62), (330, 44), (410, 60)): p.path(f"M{x+a},{y} l12,-12 l18,4 l4,14Z", "SHINE", 3)
    p.path(f"M{x},278 V78 H{x+740} V278Z", "BAND", 11); p.line(x+20, 100, x+720, 100, 5, "RED"); p.line(x+20, 256, x+720, 256, 5, "RED")
    if T.FOLLOW: p.link(x+720, x+850, 270); steam_engine(p, x+760)
    return "".join(p.o)

# ---- track-laying machine ----------------------------------------------------------------------------------------------
def sleeper(p, x, y, a=0): p.o.append(f'<g transform="translate({x:g},{y:g}) rotate({a})">'); p.path("M-30,10 V-6 L-22,-12 H22 L30,-6 V10Z", "PALE", 5); p.rect(-13, -18, 13, -11, "ORANGE", 1, 3); p.o.append("</g>")

def stack(p, x, n=4, w=4):
    for i in range(n):
        for j in range(w): sleeper(p, x+j*64, 236-i*34)
        if i: p.line(x-24, 251-i*34, x+w*64-40, 251-i*34, 6, "UMBER")

def sleeper_wagon(p, x):
    buffers(p, x-44); p.bogie(x+170, x+330); p.bogie(x+1150, x+1310)
    for a in (60, 370, 1010): stack(p, x+a, 4 if a != 370 else 2)
    p.rect(x, 250, x+1480, 284, "BAND", 3, 8); p.rect(x-10, 242, x+1490, 256, "YELLOW", 2, 5)

def gantry(p, x):
    """Crane that goes along the top of the train with sleepers."""
    for a in (x, x+330): p.path(f"M{a-26},242 L{a-14},20 H{a+34} L{a+46},242Z", "YELLOW", 8); p.circ(a-6, 238, 17, "INK"); p.circ(a+28, 238, 17, "INK")
    p.rect(x-46, -16, x+410, 38, "YELLOW", 6, 10); slats(p, x+170, -4, x+300, 26, "STEEL", 10); p.rect(x+20, 44, x+116, 110, "YELLOW", 5, 7); p.glass(x+32, 56, x+104, 100, 4, 5)
    for a in (x+140, x+270): p.line(a, 40, a, 120, 8)
    for j in range(3): sleeper(p, x+141+j*64, 142)
    p.rect(x+110, 112, x+302, 126, "STEEL", 3, 6)

def track_layer():
    """New sleepers go down to the ground, and two arms put the new rails on them."""
    p = Pen(); p.rail(-30); buffers(p, 0); p.bogie(170, 330)
    # new rail: from the side of the train down to the sleepers
    V.steel_rail(p, "M470,206 C640,206 700,250 800,310 C880,356 960,370 1130,372", "ORANGE")
    # chain that brings the sleepers down
    p.path("M1290,96 L870,330", w=44); p.o.append(p.o[-1].replace('stroke-width="44"', 'stroke-width="32"').replace(C["INK"], C["STEEL"]))
    for i in range(5): sleeper(p, 916+i*84, 284-i*47, -29)
    for a in (800, 868): sleeper(p, a, 370)
    p.circ(872, 328, 24, "RED", 7); p.circ(872, 328, 8, "INK")
    # long yellow frame like a bridge
    p.path("M44,240 H520 L640,92 H1360 L1470,240 H1900 V288 H1430 L1320,142 H680 L560,288 H44Z", "YELLOW", 10)
    for a in range(720, 1300, 110): p.path(f"M{a},104 L{a+50},132 L{a+100},104", w=5)
    for a, y in ((610, 238), (1080, 352)):                                                                                              # arms with rollers for the rail
        p.path(f"M{a-16},{y-10} L{a-8},126 H{a+22} L{a+30},{y-10}Z", "RED", 7); p.circ(a-10, y, 19, "SHINE", 6); p.circ(a+26, y, 19, "SHINE", 6)
    p.path("M690,150 L690,270 H738 L754,150Z", "RED", 7); p.path("M676,268 H752 L744,344 L712,374 L682,344Z", "SHINE", 7)                       # plough that makes the stones flat
    for a, y in ((640, 376), (614, 364), (654, 356), (590, 378), (672, 378), (756, 377)): p.circ(a, y, 8, "ROOF", 4)
    # cab at the front, engine
    c = "M44,250 V166 L82,42 Q88,24 108,24 H480 V250Z"
    p.path(c, "YELLOW", 12); p.path("M60,164 L98,50 H156 V164Z", "GLASS", 6); p.path("M82,150 L112,62 H124 L98,150Z", "SHINE")
    p.glass(178, 54, 272, 156, 5, 6); cab_door(p, 304, "YELLOW", 46, 238, 66); p.glass(392, 54, 460, 156, 5, 6); p.rect(80, 10, 492, 26, "STEEL", 4, 6)
    p.circ(74, 208, 12, "WHITE", 5); p.circ(110, 208, 12, "WHITE", 5); p.path("M230,10 V-8 H262 V10", "ORANGE", 5)
    # place for a worker above the frame
    railing(p, 900, 1240, 28, 106); worker(p, 1000, 106); worker(p, 1130, 106)
    p.path("M1290,92 V34 H1420 L1470,92Z", "YELLOW", 8); p.path("M1284,96 L1500,176 L1484,222 L1330,150Z", "YELLOW", 8)
    p.rect(1480, 60, 1880, 240, "YELLOW", 5, 10); slats(p, 1506, 86, 1660, 210, "STEEL", 15); p.rect(1690, 82, 1770, 222, "YELLOW", 3, 5); p.rect(1784, 82, 1864, 222, "YELLOW", 3, 5); p.rect(1560, 38, 1610, 60, "STEEL", 3, 6)
    p.bogie(1610, 1770); buffers(p, 1944, True)
    if T.FOLLOW: p.link(3450, 3570, 276); sleeper_wagon(p, 1990); gantry(p, 2400); sleeper_wagon(p, 3560)
    return "".join(p.o)

# ---- tunnel cleaning train of the London Underground --------------------------------------------------------------------------
def tube_body(p, x, n, front=False, back=False, roof="ROOF"):
    """Round, low body of a small tube train."""
    a = f"M{x},306 V146 Q{x+4},106 {x+90},98" if front else f"M{x},306 V122 Q{x+2},100 {x+26},98"
    b = f"H{x+n-90} Q{x+n-4},106 {x+n},146 V306Z" if back else f"H{x+n-26} Q{x+n-2},100 {x+n},122 V306Z"
    p.path(a+" "+b, "YELLOW", 12); p.clip(a+" "+b); p.rect(x-5, 80, x+n+5, 134, roof); p.unclip(); p.line(x+6, 134, x+n-6, 134, 5); p.path(a+" "+b, w=9)

def small_bogie(p, m):
    for a in (m-92, m+92): wheel(p, a, 42)
    p.path(f"M{m-130},316 H{m+130} V336 H{m+40} L{m+24},352 H{m-24} L{m-40},336 H{m-130}Z", "STEEL", 6)

def hose(p, x, s=1):
    """A pipe with a wide mouth that blows or sucks."""
    p.path(f"M{x},300 V338 L{x-30},366 H{x+30} L{x},338", "RED", 7); p.path(f"M{x-34},364 H{x+34} V378 H{x-34}Z", "ROOF", 6)

def tunnel_cleaner():
    """The first two cars are shorter than the real ones, so that the nozzles are nearer to the front."""
    p = Pen(); p.rail()
    p.box(470, 660, 350, "panels", 306); small_bogie(p, 270); small_bogie(p, 900)
    p.rect(14, 306, 62, 330, "STEEL", 4, 6); tube_body(p, 40, 1100, front=True)
    p.path("M54,216 V158 Q58,148 74,146 H112 V216Z", "GLASS", 7); p.path("M74,206 L88,156 H98 L86,206Z", "SHINE")                                 # windscreen from the side
    p.circ(66, 262, 12, "WHITE", 5); p.circ(66, 288, 9, "RED", 4); p.rect(52, 86, 106, 104, "STEEL", 4, 6)
    p.rect(150, 144, 226, 298, "YELLOW", 4, 6); p.glass(164, 158, 212, 212, 4, 5); p.line(214, 236, 214, 258, 5)
    p.glass(262, 154, 346, 216, 5, 6); p.glass(366, 154, 450, 216, 5, 6)
    p.line(262, 252, 500, 252, 9, "RED")
    slats(p, 530, 150, 810, 290, "STEEL", 14); slats(p, 830, 150, 1110, 290, "STEEL", 14)
    if T.FOLLOW:
        x = 1190; p.rect(x-50, 150, x, 296, "STEEL", 2, 6); small_bogie(p, x+150); small_bogie(p, x+430)                                      # car with the dust filters
        tube_body(p, x, 580)
        for a in (100, 310): p.rect(x+a, 150, x+a+170, 290, "YELLOW", 4, 6); p.circ(x+a+85, 220, 46, "STEEL", 7); p.circ(x+a+85, 220, 24, "BAND", 5)
        y = 1820; p.rect(y-50, 150, y, 296, "STEEL", 2, 6); small_bogie(p, y+150); small_bogie(p, y+1010)                                       # car with the fan and the nozzles
        tube_body(p, y, 330); tube_body(p, y+830, 330); p.rect(y+330, 250, y+830, 306, "YELLOW", 0, 9)
        for a in (380, 580, 780):
            p.path(f"M{y+a-34},306 V120 Q{y+a-34},92 {y+a},92 Q{y+a+34},92 {y+a+34},120 V306Z", "RED", 8)
            for q in (124, 168, 212, 256): p.circ(y+a, q, 13, "INK"); p.circ(y+a, q, 6, "SHINE")
        for a in (400, 580, 760): hose(p, y+a)
        for a, q, r in ((300, 372, 15), (482, 356, 18), (484, 60, 20), (672, 366, 16), (676, 64, 17), (884, 366, 18), (300, 58, 14)): puff(p, y+a, q, r, "ROOF")
        z = y+1210; p.rect(z-50, 150, z, 296, "STEEL", 2, 6); small_bogie(p, z+190); small_bogie(p, z+640); tube_body(p, z, 830)
    return "".join(p.o)

# ---- Swiss fire and rescue train ----------------------------------------------------------------------------------------------
def fire_train():
    """The wagon with the water comes first. On the real train it is often in the middle."""
    p = Pen(); p.rail(); o = 240
    # water: over the cab to the front
    p.path(f"M{o+452},-6 C{o+300},-44 {o+90},-46 {o-60},40 C{o-140},90 {o-190},190 {o-214},330 L{o-130},344 C{o-120},220 {o-80},130 {o-10},74 C{o+110},-2 {o+300},-8 {o+452},18Z", "SKY", 7)
    p.path(f"M{o+420},4 C{o+260},-24 {o+90},-14 {o-40},62 C{o-120},122 {o-158},220 {o-172},320", w=9); p.o.append(p.o[-1].replace(C["INK"], C["WHITE"]))
    for a, y, r in ((-226, 366, 13), (-196, 352, 11), (-160, 368, 13), (-126, 358, 11), (-96, 370, 9)): p.circ(o+a, y, r, "SKY", 5)
    buffers(p, o); p.bogie(o+220, o+400); p.bogie(o+1560, o+1740); V.deck(p, o+330, o+1950); V.windhoff_cab(p, "RED", "ROOF", x=o, long=390, front="RED")
    p.path(f"M{o+44},236 H{o+388}", w=6); p.rect(o+300, 78, o+366, 262, "RED", 4, 6); p.glass(o+312, 92, o+354, 152, 4, 5); p.line(o+290, 160, o+290, 250, 7, "YELLOW")
    p.path(f"M{o+250},34 V14 H{o+286} V34", "SKY", 6)
    # water cannon
    p.path(f"M{o+470},52 V20 H{o+530} V52Z", "RED", 7); p.path(f"M{o+540},-12 L{o+440},-8 V22 L{o+540},26Z", "YELLOW", 7); p.circ(o+520, 8, 17, "BAND", 6)
    # tank with 48,000 litres
    p.rect(o+430, 50, o+1500, 240, "ROOF", 44, 12); p.rect(o+470, 80, o+1460, 96, "WHITE", 8); p.rect(o+462, 198, o+1468, 222, "SHINE", 10)
    for a in (640, 965, 1290): p.line(o+a, 56, o+a, 234, 7)
    p.rect(o+900, 32, o+1030, 52, "STEEL", 5, 7)
    for a in (560, 965, 1370): p.path(f"M{o+a-44},258 L{o+a-26},228 H{o+a+26} L{o+a+44},258Z", "STEEL", 7)
    # pump and hoses
    p.rect(o+1540, 62, o+1930, 258, "RED", 6, 10); p.rect(o+1566, 88, o+1736, 238, "BAND", 4, 6)
    for a, y in ((1610, 130), (1692, 130), (1610, 200), (1692, 200)): p.circ(o+a, y, 29, "CREAM", 6); p.circ(o+a, y, 14, "RED", 4)
    for a in (1762, 1846): p.rect(o+a, 88, o+a+70, 238, "RED", 3, 5); p.line(o+a+14, 156, o+a+14, 180, 5)
    p.path(f"M{o+1500},214 H{o+1540}", w=13)
    if T.FOLLOW:
        x = o+2020; p.link(x-90, x+10, 278); buffers(p, x-30); p.bogie(x+190, x+370); p.bogie(x+1610, x+1790); V.deck(p, x, x+1690)                             # rescue wagon
        p.rect(x+30, 40, x+1400, 256, "RED", 5, 11); p.rect(x+24, 30, x+1406, 58, "WHITE", 5, 8)
        for a in range(x+70, x+1390, 42):
            if not (x+400 < a < x+560 or x+900 < a < x+1060): p.line(a, 70, a, 246, 5)
        for a in (420, 920): p.rect(x+a, 72, x+a+130, 250, "WHITE", 4, 7); p.glass(x+a+34, 92, x+a+96, 152, 4, 5); p.path(f"M{x+a+40},196 H{x+a+88} M{x+a+72},180 L{x+a+90},196 L{x+a+72},212", w=9)
        railing(p, x+1440, x+1600, 150, 250); V.windhoff_cab(p, "RED", "ROOF", x=x+2010, back=True, long=390, front="RED"); buffers(p, x+2010, True)
    return "".join(p.o)

# folder: (function, title, background, title ink, portrait (scale, x), landscape (scale, x), cut-out x0, x1)
TRAINS = {
    "mail-train":     (mail_train, "Mail Train", "YELLOW", "INK", (0.80, 62), (0.72, 90), -14, 1990),
    "mail-rail":      (mail_rail, "Mail Rail", "WHITE", "INK", (0.80, 62), (0.72, 90), -14, 1960),
    "steam-crane":    (steam_crane, "Steam Crane", "IVORY", "INK", (0.48, 62), (0.74, 90), -14, 2334),
    "pump-trolley":   (pump_trolley, "Pump Trolley", "CREAM", "INK", (1.50, 92), (1.10, 122), -14, 674),
    "rotary-plough":  (snow_plough, "Snow Blower", "PASTEL", "INK", (0.74, 40), (0.72, 60), -44, 2144),
    "track-layer":    (track_layer, "Track Layer", "BLUE", "YELLOW", (0.66, 62), (0.56, 90), -14, 1958),
    "tunnel-cleaner": (tunnel_cleaner, "Tube Cleaner", "MIDNIGHT", "YELLOW", (0.44, 62), (0.56, 90), 0, 1154),
    "fire-train":     (fire_train, "Fire Train", "WHITE", "RED", (0.74, 40), (0.72, 60), 0, 2204),
}
TOYS = {}
STRIPS = tuple(TRAINS)           # the small picture of the facts box
