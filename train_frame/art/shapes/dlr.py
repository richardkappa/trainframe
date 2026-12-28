"""The older trains of the Docklands Light Railway: B92 (also B90 and B2K) and B07. Owner: batch 3-underground.

One car has two halves with a joint in the middle, and one bogie below the joint. The two halves are the same,
so the second half is the first one, mirrored. 1 unit = 1 cm, rail top at y = 384.
"""
from trainart import C, Pen

END, MIDDLE = 1392, 1417                    # end of the first half, centre of the joint; the nose is at x = 66

def _car(half):
    """The complete car, 28 metres. half(p) draws from the nose to END."""
    p = Pen(); p.rail(); p.bogie(MIDDLE-95, MIDDLE+95, 38); half(p)
    p.o.append(f'<g transform="translate({2*MIDDLE},0) scale(-1,1)">'); half(p); p.o.append("</g>")
    p.bellows(END, 2*(MIDDLE-END), 50, 290)
    return "".join(p.o)

def _under(p, boxes):
    p.path(f"M150,270 H{END} V304 H150Z", "INK")
    for a, b, y, kind in boxes: p.box(a, b, y, kind)
    p.bogie(371, 561, 38); p.coupler()

# ---- B92 ---------------------------------------------------------------------------
B92 = "M1392,33 H132 Q112,33 108,50 L66,270 V310 Q66,322 78,322 H172 L186,296 H1392Z"
def _b92(p):
    _under(p, ((660, 820, 350, "panels"), (836, 980, 354, "louvre"), (996, 1160, 350, "panels")))
    p.path(B92, "RED", 12); p.clip(B92)
    p.path("M40,196 H180 C270,190 330,172 420,118 V226 C330,262 250,290 160,290 H40Z", "BLUE")          # the blue wave
    p.path("M560,160 C620,250 700,276 820,276 C930,276 990,262 1060,240 V272 C980,290 900,294 800,294 C680,294 610,270 560,206Z", "BLUE")
    p.path("M1190,206 C1260,170 1330,126 1400,112 V172 C1330,184 1260,214 1190,244Z", "BLUE")
    p.path("M40,20 H138 L90,300 H40Z", "RED"); p.path("M40,20 H126 L78,300 H40Z", "INK"); p.path("M40,300 H400 V330 H40Z", "RED")
    p.unclip(); p.path(B92, w=9)
    p.path("M114,68 H122 L95,204 H88Z", "GLASS"); p.circ(82, 254, 9, "WHITE", 4)
    p.path("M154,80 H218 Q232,80 232,94 V200 Q232,214 218,214 H140 Q126,214 128,200 L142,92 Q144,80 154,80Z", "GLASS", 6)
    p.path("M196,83 h20 l-30,128 h-20Z", "SHINE")
    for a, b in ((252, 380), (594, 720), (742, 870), (892, 1020), (1232, 1354)): p.glass(a, 80, b, 214, 12, 6, split=122)
    for x in (407, 1048):
        p.path(f"M{x-52},72 V62 Q{x-52},54 {x-44},54 H{x+202} Q{x+210},54 {x+210},62 V72", w=4)       # cover of the door motor
        p.rect(x, 74, x+158, 292, "ROOF", 0, 6)
        for a in (x+13, x+91): p.glass(a, 90, a+54, 214, 8, 6)
        p.line(x+79, 76, x+79, 290, 6); p.rect(x+74, 104, x+84, 160, "YELLOW", 2, 3); p.circ(x+79, 178, 5, "WHITE", 3)
    p.line(190, 292, END, 292, 6); p.path("M560,30 L570,18 H1010 L1020,30Z", "ROOF", 6)

def b92(): return _car(_b92)

# ---- B07 ---------------------------------------------------------------------------
B07 = "M1392,33 H170 C138,33 122,42 114,66 Q70,190 66,270 V312 Q66,326 80,326 H176 L192,296 H1392Z"
def _wave(p, top, back):
    """The blue wave with a light blue top edge. top: the top edge; back: the way back along the bottom."""
    p.path(top+back, "BLUE"); p.o.append(f'<path d="{top}" fill="none" stroke="{C["PASTEL"]}" stroke-width="11"/>')

def _b07(p):
    _under(p, ((660, 800, 350, "louvre"), (816, 1000, 354, "panels"), (1016, 1160, 350, "louvre")))
    p.path(B07, "RED", 12); p.clip(B07)
    p.path("M40,20 H142 Q118,60 108,120 L84,296 H40Z", "INK")
    p.rect(190, 76, END+10, 204, "INK"); p.path("M196,76 H330 V232 H172 Q168,232 169,226 L184,90 Q186,76 196,76Z", "INK")
    _wave(p, "M164,238 C230,250 290,234 420,196", " V244 C360,272 300,290 164,292Z")
    _wave(p, "M550,206 C640,262 720,270 800,266 C900,262 980,240 1060,208", " V232 C980,268 900,288 800,288 C700,288 620,270 550,230Z")
    _wave(p, "M1180,232 C1250,206 1280,150 1400,150", " V216 C1330,216 1290,240 1180,264Z")
    p.unclip(); p.path(B07, w=9)
    p.path("M120,72 H130 Q110,120 104,190 L100,206 H84 Q96,130 120,72Z", "GLASS"); p.path("M124,78 h6 q-18,50 -24,126 h-10 q8,-72 28,-126Z", "SHINE")
    p.circ(84, 250, 9, "WHITE", 4); p.line(150, 48, 122, 300, 4)
    p.path("M206,88 H320 V222 H182Z", "GLASS"); p.path("M276,88 h22 l-34,134 h-22Z", "SHINE")
    for a, b in ((336, 404), (578, 716), (728, 866), (878, 1030), (1220, 1370)): p.glass(a, 88, b, 194, 6)
    p.display(728, 88, 866, 194)
    for x in (418, 1046):
        p.rect(x, 66, x+146, 290, "ROOF", 0, 6)                                       # grey frame, black glass
        for a in (x+10, x+79): p.rect(a, 80, a+57, 282, "INK", 4); p.glass(a+7, 90, a+50, 214, 6); p.rect(a+7, 222, a+50, 274, "BAND", 3)
        p.line(x+73, 68, x+73, 288, 5); p.circ(x+73, 180, 6, "YELLOW", 3)
    p.line(194, 292, END, 292, 6); p.path("M470,30 L482,16 H1130 L1142,30Z", "ROOF", 6)

def b07(): return _car(_b07)
