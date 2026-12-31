#!/usr/bin/env python3
"""Shared drawing tools: pen, inks, six-colour print method, poster layout.

Drawing units: 1 unit = 1 cm of the real train (approx.). Rail top is y = 384.
Rule: use ONLY ink names from INKS for fills. Then each picture can be printed with
the six panel colours: each ink has a full colour and a small repeating dot tile.
"""
import functools, html, io, os, random, re, subprocess, sys
import numpy as np
from PIL import Image, ImageFont

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))    # the scripts run in art/
from trainframe import artdata

# Panel colours. Change these if the frame firmware uses other RGB values.
K, W, Y, R, B, G = (25,30,33), (232,232,232), (239,222,68), (178,19,24), (33,87,186), (18,95,32)
PALETTE = {K, W, Y, R, B, G}

def mix(*five):
    """5x5 tile from five colours, on a skewed lattice: even dots, no lines, and
    not aligned with the 2x2 colour blocks of JPEG and video previews."""
    return [[five[(x + 2*y) % 5] for x in range(5)] for y in range(5)]

INKS = {                                        # ink: (full colour, panel tile)
    "INK":    ("#14161c", [[K]]),
    "BAND":   ("#2f3440", [[K]]),
    "GLASS":  ("#565d6b", mix(W,K,K,K,K)),
    "STEEL":  ("#4a505e", mix(W,K,K,K,K)),
    "SHINE":  ("#7b8393", mix(W,K,W,K,K)),
    "ROOF":   ("#c2c5cf", mix(K,W,W,W,W)),
    "WHITE":  ("#f3f1ea", [[W]]),
    "PALE":   ("#dfe1e6", mix(K,W,W,W,W)),
    "YELLOW": ("#ffd02e", [[Y]]),
    "CREAM":  ("#ffe47c", mix(W,Y,W,Y,Y)),
    "IVORY":  ("#f6e3b0", mix(Y,W,Y,W,W)),
    "ORANGE": ("#ff7733", mix(Y,R,R,R,R)),
    "RED":    ("#b9242b", [[R]]),
    "ROSE":   ("#d9476e", mix(W,R,R,R,R)),
    "UMBER":  ("#5a3322", mix(R,K,R,K,G)),
    "BLUE":   ("#2b4db3", [[B]]),
    "NAVY":   ("#223b8f", mix(K,B,B,B,B)),
    "MIDNIGHT": ("#23285f", mix(B,K,B,K,K)),
    "PLUM":   ("#5c1f55", mix(R,B,K,R,B)),
    "TEAL":   ("#134650", mix(B,G,K,B,K)),
    "SKY":    ("#5b8ed2", mix(W,B,B,B,B)),
    "PASTEL": ("#8fb8e6", mix(W,B,W,B,B)),
    "GREEN":  ("#1f6b3a", [[G]]),
    "LEAF":   ("#6cab74", mix(W,G,G,G,G)),
    "FOREST": ("#173d2c", mix(G,K,G,K,K)),
}
C = {k: v[0] for k, v in INKS.items()}
FONT = "TeX Gyre Heros, Helvetica, Arial, Liberation Sans"

class Pen:
    def __init__(s): s.o = []; s.n = 0
    def _st(s, w):
        return f'stroke="{C["INK"]}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"' if w else ''
    def rect(s, x0, y0, x1, y1, f, r=0, w=0):
        s.o.append(f'<rect x="{x0:g}" y="{y0:g}" width="{x1-x0:g}" height="{y1-y0:g}" rx="{r}" fill="{C.get(f,f)}" {s._st(w)}/>')
    def path(s, d, f="none", w=0): s.o.append(f'<path d="{d}" fill="{C.get(f,f)}" {s._st(w)}/>')
    def circ(s, x, y, r, f, w=0): s.o.append(f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{C.get(f,f)}" {s._st(w)}/>')
    def line(s, x0, y0, x1, y1, w=3, ink="INK"):
        s.o.append(f'<path d="M{x0:g},{y0:g} L{x1:g},{y1:g}" stroke="{C[ink]}" stroke-width="{w}" stroke-linecap="round" fill="none"/>')
    def text(s, x, y, t, size, ink, anchor="middle"):
        s.o.append(f'<text x="{x}" y="{y}" font-family="{FONT}" font-weight="bold" font-size="{size}" text-anchor="{anchor}" fill="{C[ink]}">{t}</text>')
    def clip(s, d):
        s.n += 1; s.o.append(f'<clipPath id="c{s.n}"><path d="{d}"/></clipPath><g clip-path="url(#c{s.n})">')
    def unclip(s): s.o.append('</g>')

    # ---- parts that all trains use -------------------------------------------
    def rail(s, x0=40, x1=5200):
        s.path(f"M{x0},389 Q{x0+70},382 {x0+150},382 L{x1},382 L{x1},396 L{x0+150},396 Q{x0+70},396 {x0},389Z", "INK")
    def bogie(s, a, b, r=46):
        m = (a+b)/2; c = 384-r
        for x in (a, b): s.circ(x, c, r, "INK"); s.circ(x, c, r-13, "STEEL"); s.circ(x, c, r-19, "INK")
        s.path(f"M{a-44},286 H{b+44} V314 H{b-6} L{b-34},348 H{a+34} L{a+6},314 H{a-44}Z", "INK", 6)
        s.path(f"M{a-44},299 L{a+30},299 L{a+58},317 H{b-58} L{b-30},299 L{b+44},299 V312 H{b-20} L{b-46},339 H{a+46} L{a+20},312 H{a-44}Z", "STEEL", 5)
        s.path(f"M{m-50},276 H{m+50} L{m+40},290 H{m-40}Z", "STEEL", 5)
        s.rect(m-30, 290, m+30, 312, "STEEL", 9, 5); s.line(m-28, 301, m+28, 301, 4)
        for x in (a, b):
            s.path(f"M{x-20},316 H{x+20} L{x+17},346 Q{x},358 {x-17},346Z", "STEEL", 5); s.circ(x, 335, 9, "SHINE", 4)
        s.line(m-34, 328, m+34, 328, 5)
    def box(s, x0, x1, y1, kind="", top=282):
        s.rect(x0, top, x1, y1, "STEEL", 5, 7); w = x1-x0
        if kind == "louvre":
            n = max(3, int(w/13)-1)
            for i in range(n): x = x0+14+(w-28)*i/(n-1); s.line(x, top+20, x, y1-18, 4)
        elif kind == "panels":
            n = max(2, round(w/88))
            for i in range(n):
                x = x0+w*i/n
                if i: s.line(x, top+2, x, y1-2, 4)
                s.rect(x+w/n/2-15, top+30, x+w/n/2+15, top+42, "STEEL", 3, 4)
        elif kind == "fan": s.circ(x0+w/2, (top+y1)/2, 26, "INK"); s.circ(x0+w/2, (top+y1)/2, 13, "STEEL")
        elif kind == "vent": s.rect(x0+14, top+24, x1-14, y1-20, "INK", 3)
    def tank(s, x0, x1, y1=357):
        r = (x1-x0)/2; s.path(f"M{x0},282 H{x1} V{y1-r} Q{x1},{y1} {x0+r},{y1} Q{x0},{y1} {x0},{y1-r}Z", "STEEL", 7); s.line(x0, 312, x1, 312, 4)
    def coupler(s):
        s.rect(24, 302, 60, 332, "STEEL", 3, 6)
        s.path("M62,276 H28 L10,286 V296 L28,306 H62Z", "STEEL", 7); s.line(38, 278, 38, 304, 4)
    def glass(s, x0, y0, x1, y1, r=8, w=0, split=None, shine=True, slot=None):
        s.rect(x0, y0, x1, y1, "GLASS", r, w)
        if shine:
            t = (split or y0)+w/2; wd = x1-x0-w; q = min(20, wd*.24); hh = y1-w/2-t
            k = max(4, min(hh*.30, wd-q-8)); a = x0+w/2+(wd-q-k)*(.5 if wd < 90 else .72)
            s.path(f"M{a+k:.1f},{t:g} h{q:.1f} L{a+q:.1f},{y1-w/2:g} h{-q:.1f}Z", "SHINE")
        if split: s.line(x0, split, x1, split, w)
        if slot: s.rect(x0, slot, x1, slot+5, "BAND")          # opening top light
    def display(s, x0, y0, x1, y1, h=22):
        s.glass(x0, y0, x1, y1); s.rect(x0, y0, x1, y0+h, "INK", 6)
        m = (x0+x1)/2-32
        for i, wd in enumerate((9, 14, 7, 12, 10)): s.rect(m+i*17, y0+7, m+i*17+wd, y0+13, "YELLOW")
    def grille(s, x, f="WHITE", y=83): s.rect(x, y, x+42, y+12, f, 5, 3); s.line(x+4, y+6, x+38, y+6, 2.5)
    def button(s, x, y=126): s.rect(x, y, x+15, y+40, "INK", 3); s.circ(x+7.5, y+21, 5.5, "YELLOW")
    def doors(s, x, wd=154, f="ORANGE", y0=87, y1=271, top="WHITE", g=(98, 194), gw=41, inset=14, inner=None, step=True):
        if top: s.rect(x, 73, x+wd, y1, top, 0, 5)
        s.rect(x, y0, x+wd, y1, f, 0, 5); m = x+wd/2
        if inner:
            s.rect(x+inset+gw-2, g[0], m, g[1], inner); s.rect(m, g[0], x+wd-inset-gw+2, g[1], inner)
        for a in (x+inset, x+wd-inset-gw): s.glass(a, g[0], a+gw, g[1], 3, 6)
        s.line(m, y0+1, m, y1-1, 7)
        if step: s.rect(x-1, y1-3, x+wd+1, y1+3, "YELLOW", 0, 3)
    def roofbox(s, x, w=240, f="ROOF"):
        s.path(f"M{x},13 V37 H{x+w} V13", f, 3.5)
        for q in (76, 164): s.line(x+q*w/240, 13, x+q*w/240, 37, 3)
        for a, b in ((12, 64), (90, 150), (178, 228)):
            for y in (21, 29): s.line(x+a*w/240, y, x+b*w/240, y, 3)
    def roofhatch(s, f="ROOF"):
        s.path("M180,13 V34 Q180,41 187,41 H232 Q239,41 239,34 V13", f, 3.5)
        for y in (21, 30): s.line(191, y, 228, y, 3)
    def link(s, x0, x1, y=288):
        """The coupling between two vehicles. It goes behind all the other shapes (but after the rail), so it can be a little too long."""
        t = Pen(); t.rect(x0, y-8, x1, y+8, "STEEL", 3, 5); s.o[1:1] = t.o
    def bellows(s, x, w=60, y0=56, y1=278):
        # The end of a gangway as seen from the side: dark rubber, set in from the roof and the floor, and the
        # coupling below it. It is the same from both ends, so that a mirrored half agrees.
        m = x+w/2
        s.rect(x-3, y0+20, x+w+3, y1-6, "STEEL", 3, 6)
        for q in (m-w/6, m+w/6): s.line(q, y0+24, q, y1-10, 3)
        s.rect(x-8, y1+12, x+w+8, y1+26, "STEEL", 3, 5); s.rect(m-9, y1+7, m+9, y1+31, "INK", 4)

# ---- output -------------------------------------------------------------------
def _bg(ink, w, h): return f'<rect width="{w}" height="{h}" fill="{C[ink]}"/>' if ink else ''

def title_size(t, want, maxw):
    try:
        f = subprocess.run(["fc-match", "-f", "%{file}", FONT.split(",")[0]+":bold"], capture_output=True, text=True).stdout
        wd = ImageFont.truetype(f, 1000).getlength(t)/1000 - .02*len(t)
    except Exception: wd = .6*len(t)
    return min(want, int(maxw/wd))

def poster_svg(body, bg, size, scale, tx, ty, title=None, ink="WHITE", pos=(92, 300), want=205, maxw=1010, k=1, crisp=False, extra=""):
    w, h = size
    t = ''
    if title:
        q = title_size(title, want, maxw)
        t = (f'<text x="{pos[0]}" y="{pos[1]}" font-family="{FONT}" font-weight="bold" font-size="{q}" '
             f'letter-spacing="{-q*.02:.1f}" fill="{C[ink]}">{title}</text>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w*k}" height="{h*k}" viewBox="0 0 {w} {h}"'
            f'{" shape-rendering=\"crispEdges\"" if crisp else ""}>{_bg(bg, w, h)}{t}{extra}'
            f'<g transform="translate({tx},{ty}) scale({scale})">{body}</g></svg>')

# ---- name and fact under the train ---------------------------------------------
@functools.lru_cache(maxsize=None)
def _face(bold=True):
    f = subprocess.run(["fc-match", "-f", "%{file}", FONT.split(",")[0]+(":bold" if bold else "")],
                       capture_output=True, text=True).stdout
    return ImageFont.truetype(f, 1000)

@functools.lru_cache(maxsize=20000)
def _units(t): return _face().getlength(t)

def _width(t, size): return _units(t)*size/1000

def _wrap(t, size, max_w):
    """Lines of almost the same length, with as few lines as possible."""
    def greedy(limit):
        out = [""]
        for w in t.split():
            q = (out[-1]+" "+w).strip()
            if out[-1] and _width(q, size) > limit: out.append(w)
            else: out[-1] = q
        return out
    best = greedy(max_w); n = len(best); limit = max_w
    while limit > max_w*.4:
        limit -= max_w*.02; q = greedy(limit)
        if len(q) > n or max(_width(x, size) for x in q) > limit: break
        best = q
    return best

def caption_svg(name, fact, rail_y, bottom, x, max_w, ink="WHITE", name_size=78, fact_size=50, rail=20, min_scale=.45):
    """Draw the train name and one fact below the train. Works for all picture sizes.

    name, fact      plain text (this function does the XML escape); fact can be "" or None
    rail_y          y of the rail top (wheel bottom), in pixels
    bottom          text must stay above this y
    x, max_w        left edge and largest line width
    ink             an ink name from INKS, usually the ink of the title
    name_size, fact_size   largest font sizes; both get smaller together until the text fits
    rail            thickness of the rail line below rail_y, in pixels
    Returns (svg_text, y_of_lowest_text). All text is between rail_y + rail and bottom.
    Raises ValueError if the text does not fit at min_scale.
    """
    top = rail_y+rail; k = 1.0
    while k >= min_scale:
        a, b = name_size*k, fact_size*k
        blocks = [(a, _wrap(name, a, max_w))]+([(b, _wrap(fact, b, max_w))] if fact else [])
        rows = []; y = top+a*.34
        for i, (size, lines) in enumerate(blocks):
            if i: y += size*.42
            for line in lines: rows.append((y+size*.74, size, line)); y += size*1.16
        low = rows[-1][0]+rows[-1][1]*.215
        if low <= bottom and all(_width(t, z) <= max_w for _, z, t in rows): break
        k -= .02
    else: raise ValueError(f"no room for the caption: {name!r}, {fact!r}")
    return "".join(f'<text x="{x:g}" y="{y:.1f}" font-family="{FONT}" font-weight="bold" font-size="{z:.1f}" '
                   f'fill="{C[ink]}">{html.escape(t)}</text>' for y, z, t in rows), low

def load_facts():
    """The facts of all the batches: {subject: {"name": ..., "facts": [{"text": ..., "source": ...}, ...]}}
    "facts" is the nerdy set; "fun" is the easy set. Each entry can have both.
    A subject is a class ("377"), a class of one operator ("377-SE"), or the folder of a special train."""
    return artdata.facts()

SETS = {"nerdy": "facts", "fun": "fun"}         # name of the set -> its key in facts.json

def fact_texts(subject, kind="nerdy", operator=""):
    """One set: the facts of the class, and the extra facts "class-operator" if there are some."""
    d = load_facts(); own = d.get(f"{subject}-{operator}", {})
    return [f["text"] for f in [*own.get(SETS[kind], []), *d[subject].get(SETS[kind], [])]]

def pick_fact(subject, avoid=None, rng=random, operator="", kind="nerdy"):
    """(name, fact text) from one set.
    Give the last fact as avoid, so that it does not come two times."""
    d = load_facts(); own = d.get(f"{subject}-{operator}", {})
    t = fact_texts(subject, kind, operator)
    return own.get("name") or d[subject]["name"], rng.choice([q for q in t if q != avoid] or t)

def recolour(shapes, **swap):
    """The same drawing in other colours: recolour(class377(), LEAF="MIDNIGHT", FOREST="SKY").
    It changes each place that uses the ink. All the changes are at the same time, so two inks can change places."""
    table = {C[a]: C[b] for a, b in swap.items()}
    return re.sub(r"#[0-9a-f]{6}", lambda m: table.get(m[0], m[0]), shapes)

def contrast(a, b):
    """Contrast of two inks on the panel. 1.0 is none. Between the background and the front, 2.7 is the minimum."""
    def light(ink):
        px = [c for row in INKS[ink][1] for c in row]
        lin = lambda v: v/255/12.92 if v/255 <= .04045 else ((v/255+.055)/1.055)**2.4
        return sum(.2126*lin(r)+.7152*lin(g)+.0722*lin(b_) for r, g, b_ in px)/len(px)
    lo, hi = sorted((light(a), light(b))); return (hi+.05)/(lo+.05)

def raster(svg):
    p = subprocess.run(["rsvg-convert"], input=svg.encode(), stdout=subprocess.PIPE, check=True)
    return Image.open(io.BytesIO(p.stdout)).convert("RGBA")

def six_colour(make_svg, k=4):
    """make_svg(k, crisp) -> SVG text. Draw k times too large without smoothing, give each
    panel pixel the ink that covers most of it, then print each ink as its fixed tile."""
    big = np.asarray(raster(make_svg(k, True)).convert("RGB"))
    code = (big[..., 0].astype(np.uint32) << 16) | (big[..., 1].astype(np.uint32) << 8) | big[..., 2]
    h, w = code.shape[0]//k, code.shape[1]//k
    best = np.zeros((h, w), np.uint8); idx = np.zeros((h, w), np.uint8)
    for i, (hexv, _) in enumerate(INKS.values()):
        n = (code == int(hexv[1:], 16)).reshape(h, k, w, k).sum((1, 3)).astype(np.uint8)
        m = n > best; best[m] = n[m]; idx[m] = i
    yy, xx = np.mgrid[:h, :w]; out = np.zeros((h, w, 3), np.uint8)
    for i, (_, tile) in enumerate(INKS.values()):
        t = np.array(tile, np.uint8); m = idx == i
        out[m] = t[yy[m] % t.shape[0], xx[m] % t.shape[1]]
    im = Image.fromarray(out)
    used = {c for _, c in im.getcolors(1 << 24)}
    assert used <= PALETTE, used - PALETTE
    return im

def blended(im, f=2):
    """How a dotted picture looks from a distance (mix in linear light)."""
    a = np.asarray(im.convert("RGB")).astype(np.float32)/255
    a = np.where(a <= .04045, a/12.92, ((a+.055)/1.055)**2.4)
    h, w = a.shape[0]//f*f, a.shape[1]//f*f
    a = a[:h, :w].reshape(h//f, f, w//f, f, 3).mean((1, 3))
    return Image.fromarray((np.where(a <= .0031308, a*12.92, 1.055*a**(1/2.4)-.055)*255+.5).astype(np.uint8))
