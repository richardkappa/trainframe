"""Ten small train icons for the departure list.

    from icons import icon_svg, OPTIONS
    shapes = icon_svg(3, "class378-overground")     # SVG shapes, no <svg> tag

1 unit = 1 panel pixel. Each icon fits a box of W x H pixels (0,0 at top left). Put the
shapes in <g transform="translate(x,y)"> with whole numbers for x and y, then print the
page with trainart.six_colour. To add a train, add one line to LIVERY.
"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "art"))
from trainart import C, FONT, Pen

W, H = 108, 44

# kind: cab shape. cab: colour of the cab. low: stripe at the bottom. win: windows.
# bg: background for options 4, 5 and 9. num: text for option 8.
def _l(kind, body, cab, low, door, num, bg, win="INK", line=None, roof="WHITE", ink="INK", skirt=None):
    return dict(kind=kind, body=body, cab=cab, low=low, door=door, num=num, bg=bg, win=win, line=line,
                roof=roof, ink=ink, skirt=skirt or low)
LIVERY = {
    "class378-overground":  _l("star", "WHITE", "YELLOW", "BLUE", "ORANGE", "378", "ORANGE", line="ORANGE"),
    "class377-southern":    _l("gang", "WHITE", "GREEN", "GREEN", "GREEN", "377", "GREEN", line="YELLOW"),
    "class465-southeastern": _l("net", "WHITE", "YELLOW", "BLUE", "BLUE", "465", "BLUE"),
    "class700-thameslink":  _l("desiro", "WHITE", "WHITE", "WHITE", "BLUE", "700", "RED", line="YELLOW", roof="INK"),
    "class375-southeastern": _l("gang", "NAVY", "NAVY", "NAVY", "PASTEL", "375", "YELLOW", win="WHITE", line="ORANGE", roof="NAVY", ink="WHITE"),
    "class376-southeastern": _l("star", "NAVY", "NAVY", "NAVY", "PASTEL", "376", "SKY", win="WHITE", line="ORANGE", roof="NAVY", ink="WHITE"),
    "clan-line":            _l("steam", "GREEN", "GREEN", "INK", "GREEN", "35028", "YELLOW", ink="WHITE"),
    "british-pullman":      _l("coach", "IVORY", "UMBER", "UMBER", "UMBER", "Pullman", "RED"),
}

# ---- parts --------------------------------------------------------------------
def _nose(kind, x, y0, y1, x1):
    """Side outline of a vehicle that faces left."""
    h = y1-y0; f = lambda a, b: f"{x+a*h:.1f},{y0+b*h:.1f}"
    d = {"star":   f"Q{f(.12,0)} {f(.10,.22)} L{f(0,.80)} L{f(.08,1)}",
         "net":    f"Q{f(.26,0)} {f(.20,.2)} L{f(.03,.76)} H{x} V{y1}",
         "desiro": f"Q{f(.36,.02)} {f(.24,.28)} Q{f(.02,.68)} {x},{y1-.1*h:.1f} L{f(.06,1)}",
         "coach":  f"Q{x},{y0} {f(0,.24)} V{y1}"}
    d["gang"] = d["star"]
    top = {"star": .42, "gang": .42, "net": .55, "desiro": .66, "coach": .3}[kind]
    return f"M{x1},{y0} H{x+top*h:.1f} {d[kind]} H{x1}Z"

def _wheel(p, x, y, r):
    p.circ(x, y, r, "INK")
    if r >= 4: p.circ(x, y, r*.42, "WHITE")

def _side(p, L, x, y0, x1, y1, cab, wins=(), doors=(), wy=None, low=5, roof=4, nose=None, end=True, w=2):
    """One vehicle, side view. cab: width of the cab paint. wins, doors: (x0, x1) pairs. wy: window top, bottom."""
    k = L["kind"]; h = y1-y0; a, b = wy or (y0+roof+4, y1-low-5); d = _nose(k, x, y0, y1, x1 if end else x1+20)
    if k == "gang": p.rect(x-3, y0+h*.2, x+5, y1-3, "INK", 1)
    p.clip(d if end else f"{d}")
    p.rect(x, y0, x1+20, y1, L["body"])
    if k == "gang" and L["body"] == "WHITE":                              # Southern: green front, then white
        q = max([v for _, v in doors[:1]] or [x+cab])+h*.35
        p.path(f"M{x},{y0} H{q-h*.15:.1f} Q{q+h*.25:.1f},{(y0+y1)/2} {q-h*.15:.1f},{y1} H{x}Z", "GREEN")
    p.rect(x, y1-low, x1+20, y1, L["low"]); p.rect(x+(0 if k == "desiro" else cab*.5), y0, x1+20, y0+roof, L["roof"])
    if L["line"]: p.rect(x+cab, y0+roof, x1+20, y0+roof+2, L["line"])
    if k in ("star", "gang"):
        p.rect(x-2, y0, x+cab, y1, L["cab"])
        if L["skirt"] != L["cab"]: p.rect(x-2, y1-low, x+cab, y1, L["skirt"])
        if L["body"] == "NAVY": p.rect(x-2, y1-low-h*.2, x+cab*.36, y1-low+1, "YELLOW")
        elif k == "gang": p.rect(x-2, y1-low-h*.16, x+cab*.4, y1-low+1, "YELLOW")
    if k == "net":
        p.path(f"M{x-2},{y0} H{x+h*.36:.1f} L{x+h*.18:.1f},{y1} H{x-2}Z", "YELLOW")
        p.path(f"M{x-2},{y0+h*.14:.1f} H{x+h*.32:.1f} L{x+h*.2:.1f},{y0+h*.6:.1f} H{x-2}Z", "INK")
        p.rect(x-2, y1-low+1, x+h*.4, y1, L["skirt"])
    if k == "desiro":
        p.path(f"M{x-2},{y0} H{x+h*.74:.1f} Q{x+h*.44:.1f},{y0+h*.3:.1f} {x+h*.32:.1f},{y0+h*.64:.1f} H{x-2}Z", "INK")
        p.rect(x-2, y0+h*.64, x+h*.26, y0+h*.64+max(3, h*.1), "YELLOW")
    if k == "coach":
        p.rect(x, y0, x1+20, y1, "UMBER"); p.rect(x, y0, x1+20, y0+roof, "WHITE"); p.rect(x, a-2, x1+20, b+2, "IVORY")
    for m, n in doors:
        g = (n-m)/2; c = L["door"]
        if k == "coach": continue
        green = k == "gang" and c == "GREEN"
        p.rect(m, y0+roof, n, y1-1, "YELLOW" if green else c, 0, w)
        if n-m >= 14: p.rect(m+3, a, m+g-1, b, "INK"); p.rect(m+g+1, a, n-3, b, "INK"); p.line(m+g, b, m+g, y1-2, 1.6)
        else: p.rect(m+3, a, n-3, b, "INK")
    for m, n in wins:
        p.rect(m, a, n, b, L["win"], 1)
        if n-m >= 14 and L["win"] == "INK" and k != "coach":
            s = (b-a)*.4; p.path(f"M{n-5},{a+2} h2.5 L{n-5-s+2.5:.1f},{b-2} h-2.5Z", "WHITE")
        if k == "coach": m2 = (m+n)/2; p.path(f"M{m2-2.5},{b-2} l1.2,-5 h2.6 l1.2,5Z", "YELLOW")
    p.unclip(); p.path(d, w=w)

def _sidewin(p, L, x, y0, y1, s):
    """Cab side window, only for cabs with a painted front."""
    if L["kind"] in ("star", "gang"): p.rect(x, y0, x+s, y1, L["win"], 1)

def _loco(p, w=2, tender=True, number=None):
    """Steam locomotive, 104 x 42 units. Wheels stand on y = 42."""
    p.rect(6, 27, 78, 33, "INK")
    if tender:
        p.path("M83,11 L87,6 L91,8 L95,5 L100,10Z", "INK", w)
        p.rect(81, 11, 103, 30, "GREEN", 1, w); p.rect(84.5, 14.5, 99.5, 16.5, "YELLOW"); p.rect(76, 29, 103, 33, "INK")
    p.rect(20, 10, 64, 27, "GREEN", 0, w); p.rect(20, 10, 28, 27, "INK")                     # boiler, smokebox
    p.rect(28, 14, 63, 16, "YELLOW"); p.path("M44,9 Q44,5 47.5,5 Q51,5 51,9Z", "GREEN", w)
    p.rect(17, 3, 25, 9, "INK", 1); p.rect(15.5, 2, 26.5, 5, "INK", 1)                         # chimney
    p.path("M8,27 V13 Q8,10 11,10 H24 V27Z", "GREEN", w); p.rect(12, 14, 14, 24, "YELLOW")    # smoke deflector
    p.rect(62, 5, 77, 31, "GREEN", 0, w); p.rect(60, 4, 79, 7, "INK", 1); p.rect(65.5, 10.5, 73.5, 18, "WHITE", 0, w*.7)
    if not number: p.rect(37, 19, 53, 22, "RED"); p.circ(45, 20.5, 3.6, "YELLOW", w*.6)
    p.rect(3, 28, 8, 34, "RED", 0, w*.8); p.rect(0, 29, 2.5, 33, "INK")
    for x, r in ((12, 4.6), (21, 4.6), (71, 4.6)) + (((86, 4.6), (98, 4.6)) if tender else ()):
        p.circ(x, 42-r, r, "INK"); p.circ(x, 42-r, r-1.9, "GREEN")
    for x in (33, 47, 61):
        p.circ(x, 34, 8, "INK"); p.circ(x, 34, 5.8, "GREEN"); p.circ(x, 34, 2.4, "INK")
    p.line(24, 34, 61, 35, 3.6*w/2+.6); p.line(24, 34, 61, 35, 1.7*w/2, "WHITE")

def _group(p, x, y, s, fn):
    p.o.append(f'<g transform="translate({x},{y}) scale({s})">'); fn(2/s); p.o.append("</g>")

def _face(p, L, x, y, w, h, wheels=True):
    """Front view in a box w x h."""
    k = L["kind"]; X = lambda a: x+a*w; Y = lambda b: y+b*h; m = x+w/2
    if k == "steam":
        r = w*.31; cy = Y(.45)
        for s in (-1, 1): p.rect(m+s*w*.20-w*.05, Y(.82), m+s*w*.20+w*.05, Y(1), "INK")
        p.rect(X(.03), Y(.16), X(.15), Y(.68), "GREEN", 1, 2); p.rect(X(.85), Y(.16), X(.97), Y(.68), "GREEN", 1, 2)
        p.rect(m-w*.14, Y(0), m+w*.14, Y(.16), "INK", 1)
        p.circ(m, cy, r+1, "GREEN", 2); p.circ(m, cy, r-2, "INK"); p.circ(m, cy, r-4.5, "WHITE"); p.circ(m, cy, r-6, "INK")
        p.circ(m, cy, 2, "WHITE")
        p.rect(X(0), Y(.72), X(1), Y(.88), "RED", 1, 2)
        for s in (.14, .86): p.circ(X(s), Y(.8), 3.6, "WHITE", 2)
        p.circ(m, Y(.71), 2.6, "WHITE", 1.6); return
    body = f"M{X(.05)},{Y(.88)} V{Y(.26)} Q{X(.07)},{Y(.02)} {X(.32)},{Y(.02)} H{X(.68)} Q{X(.93)},{Y(.02)} {X(.95)},{Y(.26)} V{Y(.88)}Z"
    if wheels:
        for s in (.16, .70): p.rect(X(s), Y(.86), X(s+.14), Y(1), "INK")
    p.clip(body)
    main = {"star": L["cab"], "gang": L["cab"], "net": "WHITE", "desiro": "WHITE", "coach": "UMBER"}[k]
    p.rect(x, y, x+w, y+h, main)
    if k == "star":
        p.rect(x, Y(.72), x+w, y+h, L["skirt"]); p.rect(X(.12), Y(.24), X(.36), Y(.52), "INK", 1); p.rect(X(.64), Y(.24), X(.88), Y(.52), "INK", 1)
        if L["body"] == "NAVY": p.rect(X(.05), Y(.58), X(.95), Y(.74), "YELLOW")
        p.rect(X(.41), Y(.14), X(.59), Y(.74), L["cab"] if L["body"] != "NAVY" else "YELLOW", 0, 1.6); p.rect(X(.45), Y(.24), X(.55), Y(.48), "INK")
    if k == "gang":
        p.rect(x, Y(.56), x+w, Y(.76), "YELLOW"); 
        p.rect(X(.10), Y(.22), X(.32), Y(.50), "WHITE" if L["body"] == "NAVY" else "INK", 1); p.rect(X(.68), Y(.22), X(.90), Y(.50), "WHITE" if L["body"] == "NAVY" else "INK", 1)
        p.rect(X(.37), Y(.10), X(.63), Y(.80), "INK", 1, 2); p.rect(m-3, Y(.16), m-1.5, Y(.74), "WHITE"); p.rect(m+1.5, Y(.16), m+3, Y(.74), "WHITE")
    if k == "net":
        p.rect(x, Y(.52), x+w, Y(.74), "YELLOW"); p.rect(x, Y(.74), x+w, y+h, "BLUE")
        p.path(f"M{X(.12)},{Y(.52)} L{X(.16)},{Y(.16)} H{X(.84)} L{X(.88)},{Y(.52)}Z", "INK")
        for s in (.38, .62): p.rect(X(s)-.9, Y(.18), X(s)+.9, Y(.52), "WHITE")
    if k == "desiro":
        p.path(f"M{X(.10)},{Y(.52)} Q{X(.12)},{Y(.09)} {X(.34)},{Y(.09)} H{X(.66)} Q{X(.88)},{Y(.09)} {X(.90)},{Y(.52)} L{X(.68)},{Y(.62)} H{X(.32)}Z", "INK")
        p.path(f"M{x},{Y(.56)} L{X(.30)},{Y(.66)} H{X(.70)} L{x+w},{Y(.56)} V{Y(.70)} L{X(.70)},{Y(.79)} H{X(.30)} L{x},{Y(.70)}Z", "YELLOW")
    if k == "coach":
        p.rect(x, Y(.24), x+w, Y(.54), "IVORY"); p.rect(x, y, x+w, Y(.16), "WHITE")
        p.rect(X(.34), Y(.18), X(.66), Y(.86), "INK", 1, 2); p.rect(m-3, Y(.24), m-1.5, Y(.80), "WHITE"); p.rect(m+1.5, Y(.24), m+3, Y(.80), "WHITE")
        for s in (.12, .74): p.rect(X(s), Y(.28), X(s+.14), Y(.50), "INK")
    p.unclip(); p.path(body, w=2)
    if k in ("star", "gang", "net"):
        q = {"star": .64, "gang": .66, "net": .63}[k]
        for s in (.21, .79): p.circ(X(s), Y(q), w*.055+.4, "WHITE", 1.6)
    if k == "desiro":
        for s in (.19, .81): p.circ(X(s), Y(.70), w*.055+.4, "WHITE", 1.6)
    p.rect(m-3, Y(.86), m+3, Y(.95), "INK", 1)

def _track(p, x0, x1, y=42): p.rect(x0, y, x1, y+2, "INK")

# ---- the ten options ------------------------------------------------------------
def option1(p, L):
    """Mini side view: one full car, as in the big picture."""
    if L["kind"] == "steam": return _group(p, 2, 1, 1, lambda w: _loco(p, w))
    c = L["kind"] == "coach"
    p.rect(12, 33, 98, 37, "INK")
    _side(p, L, 5, 5, 106, 34, 16, [(9, 21), (25, 37), (41, 53), (57, 69), (73, 85), (89, 101)] if c else [(24, 34), (55, 75), (94, 102)],
          [(37, 52), (78, 92)], (13, 23), low=5, roof=5)
    if not c: _sidewin(p, L, 14, 13, 22, 5)
    for x in (20, 32, 82, 94): _wheel(p, x, 38, 5)

def _bignose(p, L, x, y0, y1, x1):
    h = y1-y0; c = L["kind"] == "coach"
    p.rect(x+10, y1-1, x1, y1+3, "INK"); p.rect(x-7, y1-7, x+4, y1-1, "INK", 1)
    _side(p, L, x, y0, x1, y1, h*.62, [(x+8, x+30), (x+37, x+59), (x+66, x+88)] if c else [(x+h*.62+35, x1)],
          [(x+h*.62+6, x+h*.62+30)], (y0+11, y0+22), low=7, roof=6, end=False)
    if not c: _sidewin(p, L, x+13, y0+10, y0+21, 7)
    for q in (x+20, x+40): p.circ(q, 37, 6.5, "INK"); p.circ(q, 37, 2.6, "WHITE")

def option2(p, L):
    """Big nose: close view of the cab, with a slanted cut."""
    p.clip("M0,0 H98 L86,44 H0Z")
    if L["kind"] == "steam": _group(p, 11, -2, 1.09, lambda w: _loco(p, w, False))
    else: _bignose(p, L, 14, 1, 36, 108)
    p.unclip()

def option3(p, L):
    """Front view."""
    _face(p, L, 32, 0, 44, 44)

def option4(p, L):
    """Round badge: the nose in a circle of the train's colour."""
    ring = "M54,1 A21,21 0 1 1 53.99,1Z"
    p.path(ring, L["bg"]); p.clip(ring)
    if L["kind"] == "steam": _group(p, 37, 4, .78, lambda w: _loco(p, w, False))
    else: _mini(p, L, 40, 9, 31, 100, True)
    p.rect(30, 35.5, 80, 38, "INK"); p.unclip(); p.path(ring, w=2.4)

def _halo(p, d, w=6, ink="WHITE"):
    """Light edge, so that a train stands out on a background of the same colour."""
    p.o.append(f'<path d="{d}" fill="{C[ink]}" stroke="{C[ink]}" stroke-width="{w}" stroke-linejoin="round"/>')

def _mini(p, L, x, y0, y1, x1, badge=False):
    _halo(p, _nose(L["kind"], x, y0, y1, x1+20)+(f"M{x-3},{y0+5} H{x} V{y1-2} H{x-3}Z" if L["kind"] == "gang" else ""))
    h = y1-y0; c = L["kind"] == "coach"
    p.rect(x+6, y1, x1, y1+2, "INK")
    _side(p, L, x, y0, x1, y1, h*.6, [(x+5, x+14), (x+18, x+27), (x+31, x+40), (x+44, x+53), (x+57, x+66)] if c else () if badge else [(x+h*.6+16, x+h*.6+30), (x+h*.6+45, x1)],
          [(x+h*.6+4, x+h*.6+16)] if badge else [(x+h*.6+4, x+h*.6+13), (x+h*.6+33, x+h*.6+42)], (y0+h*.33, y0+h*.62), low=max(3, round(h*.18)), roof=3, end=False)
    if not c: _sidewin(p, L, x+h*.32, y0+h*.33, y0+h*.62, 4)
    for q in (x+11, x+21, x+66): _wheel(p, q, y1+1, 4)

def option5(p, L):
    """Mini poster: coloured tile, train on a rail that goes out of the picture."""
    d = "M7,1 H101 Q107,1 107,7 V37 Q107,43 101,43 H7 Q1,43 1,37 V7 Q1,1 7,1Z"
    p.path(d, L["bg"]); p.clip(d)
    if L["kind"] == "steam": _group(p, 9, -1, .92, lambda w: _loco(p, w))
    else: _mini(p, L, 13, 8, 33, 118)
    p.rect(8, 37.5, 110, 40, "INK"); p.unclip()

def option6(p, L):
    """Two-car train: long and thin."""
    if L["kind"] == "steam":
        _group(p, 0, 11, .74, lambda w: _loco(p, w*.85))
        P = LIVERY["british-pullman"]; p.rect(76, 33, 80, 36, "INK"); p.rect(80, 34, 107, 38, "INK")
        _side(p, P, 80, 16, 107, 35, 6, [(84, 90), (94, 100)], (), (22, 29), low=4, roof=3)
        for x in (86, 101): _wheel(p, x, 38.5, 3.6)
        return
    c = L["kind"] == "coach"; p.rect(8, 32, 102, 36, "INK"); p.rect(52, 18, 58, 32, "INK")
    R = dict(L, kind="coach") if c else L
    _side(p, L, 2, 13, 53, 33, 11, [(6, 13), (17, 24), (28, 35), (39, 48)] if c else [(17, 24), (39, 49)], [(27, 36)], (19, 26), low=4, roof=3)
    q = _rear(p, R, 57, 13, 106, 33, c)
    if not c: _sidewin(p, L, 8, 19, 26, 3.5)
    for x in (10, 18, 38, 46, 64, 72, 91, 99): _wheel(p, x, 36.5, 3.5)

def _rear(p, L, x, y0, x1, y1, c):
    """The second car: the same colours, no cab."""
    if c: return _side(p, L, x, y0, x1, y1, 0, [(61, 68), (72, 79), (83, 90), (94, 102)], (), (19, 26), low=4, roof=3)
    p.rect(x, y0, x1, y1, L["body"]); p.rect(x, y1-4, x1, y1, L["low"]); p.rect(x, y0, x1, y0+3, L["roof"])
    if L["line"]: p.rect(x, y0+3, x1, y0+5, L["line"])
    for a, b in ((61, 68), (83, 102)): p.rect(a, 19, b, 26, L["win"], 1)
    p.rect(71, y0+3, 80, y1-1, "YELLOW" if L["door"] == "GREEN" else L["door"], 0, 2); p.rect(74, 19, 77, 26, "INK")
    p.rect(x, y0, x1, y1, "none", 1, 2)

def option7(p, L):
    """Toy train: short, tall and round, with big wheels."""
    k = L["kind"]
    if k == "steam":
        p.rect(24, 28, 84, 34, "INK"); p.rect(20, 27, 26, 35, "RED", 1, 2)
        p.rect(29, 12, 64, 29, "GREEN", 4, 2); p.path("M38,13 V28 H33 Q29,28 29,24 V17 Q29,13 33,13Z", "INK"); p.rect(44, 13, 47, 28, "YELLOW")
        p.path("M31,12 L29,3 H42 L40,12Z", "INK", 2); p.path("M49,12 Q49,6 54,6 Q59,6 59,12Z", "YELLOW", 2)
        p.rect(62, 6, 83, 31, "GREEN", 1, 2); p.rect(59, 2, 86, 7, "INK", 2); p.rect(67, 11, 78, 20, "WHITE", 1, 2)
        for x, r in ((33, 6), (50, 8.5), (71, 8.5)): p.circ(x, 43-r, r, "INK"); p.circ(x, 43-r, r-2.4, "RED"); p.circ(x, 43-r, 1.8, "INK")
        return
    x, y0, x1, y1 = 22, 2, 87, 33; c = k == "coach"; p.rect(28, 32, 82, 36, "INK")
    _side(p, L, x, y0, x1, y1, 20, [(27, 38), (43, 54), (59, 70), (74, 83)] if c else [(68, 82)], [(46, 62)], (11, 21), low=6, roof=5)
    if not c: _sidewin(p, L, 32, 11, 21, 8)
    p.rect(x-5, 27, x+2, 32, "INK", 1); p.rect(x1, 27, x1+5, 32, "INK", 1)
    for q in (33, 46, 63, 76): p.circ(q, 37, 6.2, "INK"); p.circ(q, 37, 3.4, "RED")

def option8(p, L):
    """Number train: the class number is on the side."""
    t = L["num"]; size = {3: 27, 5: 21}.get(len(t), 16); k = L["kind"]; ink = L["ink"]
    if k == "steam":
        p.rect(4, 31, 106, 36, "INK"); p.rect(1, 29, 6, 36, "RED", 0, 2)
        p.rect(24, 9, 106, 32, "GREEN", 1, 2); p.rect(15, 2, 26, 6, "INK", 1); p.rect(17, 3, 24, 10, "INK")
        p.path("M8,32 V13 Q8,9 12,9 H27 V32Z", "GREEN", 2); p.rect(13, 14, 15, 28, "YELLOW")
        p.text(66, 28, t, 23, "WHITE")
        for x, r in ((13, 4.5), (24, 4.5), (41, 7), (57, 7), (73, 7), (95, 4.5)): p.circ(x, 43-r, r, "INK"); p.circ(x, 43-r, r-2.3, "GREEN")
        return
    p.rect(12, 34, 100, 38, "INK"); M = dict(L)
    if k == "gang" and L["body"] == "WHITE": M.update(body="GREEN", ink="WHITE")
    if k == "coach": ink = "IVORY"
    _side(p, M, 5, 3, 106, 35, 20, (), (), (12, 24), low=4, roof=4)
    if k == "coach": p.rect(6, 8, 105, 30, "UMBER"); p.text(56, 25, t, 21, "IVORY")
    else:
        _sidewin(p, L, 15, 11, 21, 7); p.text(67, 30, t, 27, "WHITE" if M["body"] != "WHITE" else "INK")
    for x in (20, 32, 82, 94): _wheel(p, x, 39, 4.6)

def option9(p, L):
    """Tunnel: the front comes out of a brick tunnel."""
    arch = "M18,43 V31 A36,30 0 0 1 90,31 V43Z"
    p.path(arch, "RED"); p.clip(arch)
    for i in range(1, 14):
        a = math.pi*i/14; p.line(54-24*math.cos(a), 31-20*math.sin(a), 54-40*math.cos(a), 31-34*math.sin(a), 1.6, "WHITE")
    for y in (31, 37): p.line(18, y, 28, y, 1.6, "WHITE"); p.line(80, y, 90, y, 1.6, "WHITE")
    p.unclip(); p.path(arch, w=2); p.path("M26,44 V31 A28,23.5 0 0 1 82,31 V44Z", "INK")
    x, y, w, h = 35, 10, 38, 34
    p.clip("M0,0 H108 V38 H0Z")
    if L["kind"] == "steam": _halo(p, f"M{x+1},{y+5} H{x+13} V{y} H{x+25} V{y+5} H{x+37} V44 H{x+1}Z", 3)
    else: _halo(p, f"M{x+2},44 V{y+9} Q{x+3},{y+1} {x+12},{y+1} H{x+26} Q{x+35},{y+1} {x+36},{y+9} V44Z", 5)
    p.unclip()
    _face(p, L, x, y, w, h)

def option10(p, L):
    """Three-quarter view: the front and the side at the same time."""
    k = L["kind"]
    e = lambda x, a: (4+(x-40)*.13) + a*(31-(x-40)*.21)                     # y on the side at x, a = 0 (roof) to 1 (sill)
    def quad(x0, x1, a, b, f, w=0): p.path(f"M{x0},{e(x0,a):.1f} L{x1},{e(x1,a):.1f} L{x1},{e(x1,b):.1f} L{x0},{e(x0,b):.1f}Z", f, w)
    if k == "steam":
        quad(24, 98, .84, 1.12, "INK"); quad(24, 84, .10, .80, "GREEN", 2); quad(34, 82, .22, .30, "YELLOW")
        quad(82, 104, -.12, .95, "GREEN", 2); quad(87, 97, .12, .46, "WHITE", 1.6); p.path("M58,6 Q58,2 62,2 Q67,2 67,7Z", "GREEN", 2)
        for x, r in ((52, 7), (66, 6.4), (79, 5.8), (95, 4)): p.circ(x, 41.5-r-(x-50)*.09, r, "INK"); p.circ(x, 41.5-r-(x-50)*.09, r-2.2, "GREEN")
        _face(p, L, 3, 0, 40, 43); return
    p.path("M36,30 H102 L99,35 L44,41 H36Z", "INK")
    for x, r in ((48, 5), (58, 4.6), (90, 3.6), (97, 3.3)): p.circ(x, 41.5-r-(x-44)*.07, r, "INK"); p.circ(x, 41.5-r-(x-44)*.07, 1.4 if r > 4 else 0, "WHITE")
    c = k == "coach"
    quad(32, 105, 0, 1, "UMBER" if c else L["body"]); 
    if k == "gang" and L["body"] == "WHITE": p.path(f"M32,3 L68,{e(68,0):.1f} Q78,18 68,{e(68,1):.1f} L32,35Z", "GREEN")
    if c: quad(32, 105, .2, .62, "IVORY")
    else: quad(32, 105, .82, 1, L["low"])
    quad(32, 105, 0, .13, "WHITE" if c else L["roof"])
    if L["line"] and not c: quad(32, 105, .13, .19, L["line"])
    if c:
        for a, b in ((44, 53), (57, 65), (69, 76), (80, 86), (90, 95), (98, 102)): quad(a, b, .27, .56, "INK")
    else:
        for a, b in ((44, 51), (68, 80), (94, 102)): quad(a, b, .27, .58, L["win"])
        for a, b in ((54, 65), (83, 91)): quad(a, b, .15, .97, "YELLOW" if L["door"] == "GREEN" else L["door"], 2); quad(a+3, b-3, .27, .58, "INK")
    quad(32, 105, 0, 1, "none", 2)
    _face(p, L, 2, 1, 40, 42)

OPTIONS = {1: ("Side view", option1), 2: ("Big nose", option2), 3: ("Front view", option3), 4: ("Round badge", option4),
           5: ("Mini poster", option5), 6: ("Two cars", option6), 7: ("Toy train", option7), 8: ("Number train", option8),
           9: ("Tunnel", option9), 10: ("Front and side", option10)}

def icon_svg(option, train):
    """SVG shapes for one icon. option: 1 to 10. train: a folder name from art/."""
    p = Pen(); p.n = (option*100+list(LIVERY).index(train))*100               # clip ids that are not the same on one page
    OPTIONS[option][1](p, LIVERY[train]); return "".join(p.o)
