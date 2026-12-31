"""Style "orange_side": flat side view on one strong colour, large station name.

A style is a module or package with:
    INKS                          name -> (hex colour, six-colour tile)
    BACKGROUNDS                   names of the background choices
    svg(scene, width, height, levels=0) -> SVG text (viewBox is width x height)
                                     levels: the number of grays of the panel, or 0 if it has colours
    GRAY_INKS, GRAYS              the inks with PAPER, and levels -> {ink: gray, 0 to 15}
Every colour in the SVG must be the hex colour of an ink.
"""
from __future__ import annotations

from dataclasses import replace

from ... import art
from ...night import Night
from ...scene import Scene
from ...text import escape, fit, width, wrap
from . import night
from .inks import BACKGROUNDS, C, GRAY_INKS, GRAYS, INKS, mixed, readable

LABEL = "Poster, side view"
FONT = "TeX Gyre Heros"


_INK_OF = {v: k for k, v in C.items()}
ICON_W, ICON_H = 108, 44        # size of icon.svg; 1 unit is 1 panel pixel
ICON_LEFT = 16                  # empty units at the left of a toy train


def toy():
    """A simple 100 x 40 unit train, for a train that has no drawing in art/."""
    ink = C["INK"]
    return (f'<g stroke="{ink}" stroke-width="3" stroke-linejoin="round"><path d="M12,2 H97 V31 H2 V16Z" fill="{C["ROOF"]}"/>'
            f'<path d="M12,2 H22 V31 H2 V16Z" fill="{C["YELLOW"]}"/></g>'
            + "".join(f'<rect x="{x}" y="8" width="12" height="11" fill="{C["BAND"]}"/>' for x in (27, 59, 77))
            + f'<rect x="42" y="5" width="13" height="26" fill="{C["SKY"]}" stroke="{ink}" stroke-width="2"/>'
            + "".join(f'<circle cx="{x}" cy="34" r="5.5" fill="{ink}"/>' for x in (18, 82)))


RAIL = f'<path d="M30,389 Q100,382 180,382 L5200,382 L5200,396 L180,396 Q100,396 30,389Z" fill="{C["INK"]}"/>'


def train(key):
    """The large drawing without its rail."""
    return art.shapes(key) or f'<g transform="translate(20,-20) scale(10)">{toy()}</g>'


class Canvas:
    def __init__(self, w, h, scene, levels=0):
        self.w, self.h, self.gray, self.levels = w, h, bool(levels), levels
        self.lines = False              # draw a line around the white boxes
        bg, self.fg = BACKGROUNDS.get(scene.background, BACKGROUNDS["orange"])
        own = art.drawing(scene.art)
        if scene.background == "train" and own and own.background in _INK_OF and own.ink in _INK_OF:
            bg, self.fg = _INK_OF[own.background], _INK_OF[own.ink]
        if levels:
            bg, self.fg = "PAPER", "INK"
        else:
            self.fg = readable(bg, self.fg)
        self.bg = bg
        self.dots = not levels and mixed(bg)        # words on it are always bold
        self.o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
                  f'<rect width="{w}" height="{h}" fill="{C[bg]}"/>']

    def text(self, x, y, s, size, ink, bold=True, anchor="start", max_w=None, min_size=None, spacing=0.0):
        if self.gray:                   # dots make small letters unclear
            ink = {"RED": "INK", "YELLOW": "WHITE"}.get(ink, ink)
        if max_w:
            s, size = fit(s, size, max_w, min_size or size * .7, bold, spacing)
        sp = f' letter-spacing="{spacing*size:.2f}"' if spacing else ""
        self.o.append(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{FONT}" font-weight="{"bold" if bold else "normal"}" '
                      f'font-size="{size:.1f}"{sp} fill="{C[ink]}" text-anchor="{anchor}">{escape(s)}</text>')
        return size

    def box(self, x, y, w, h):
        """A white box for texts."""
        edge = f' stroke="{C["INK"]}" stroke-width="3"' if self.lines else ""
        self.o.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="18" fill="{C["WHITE"]}"{edge}/>')

    def rect(self, x, y, w, h, ink, r=0):
        self.o.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{C[ink]}"/>')

    def halo(self, body, s):
        """On a panel with grays, a thin white edge around the train: it is then clear on each background."""
        if not self.gray:
            return body
        n = len(self.o)
        r = max(7, min(14, 1.6 / s))
        return (f'<filter id="halo{n}" x="-2%" y="-10%" width="104%" height="120%" color-interpolation-filters="sRGB">'
                f'<feMorphology in="SourceAlpha" operator="dilate" radius="{r:.1f}" result="wide"/>'
                f'<feFlood flood-color="{C["WHITE"]}"/><feComposite in2="wide" operator="in"/>'
                f'<feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter><g filter="url(#halo{n})">{body}</g>')

    def train(self, key, x, y, s, clip=None, body=None):
        """Put a drawing with its left end at x and its rail at y."""
        g = f'<g transform="translate({x:.1f},{y-396*s:.1f}) scale({s:.4f})">{body or RAIL + train(key)}</g>'
        if clip:
            cx, cy, cw, ch, r = clip
            cid = f"box{len(self.o)}"
            g = (f'<clipPath id="{cid}"><rect x="{cx:.1f}" y="{cy:.1f}" width="{cw:.1f}" height="{ch:.1f}" rx="{r}"/></clipPath>'
                 f'<g clip-path="url(#{cid})">{g}</g>')
        self.o.append(g)

    def large(self, key, x, y, s):
        """The large train, with as many vehicles as go into the picture."""
        own = art.drawing(key)
        t = own and art.whole(own.folder)
        body = RAIL + self.halo(train(key), s) if self.gray else None
        if t and (t.back or t.car):
            n = next((n for n in range(t.least, t.most) if x + (t.front[0] + t.length(n)) * s >= self.w), t.most)
            body = f'{RAIL}<g transform="translate({t.front[0]},0)">{self.halo(art.side_view(own.folder, n, False), s)}</g>'
        self.train(key, x, y, s, body=body)

    def icon(self, key, x, y, s=1.0):
        """Put a toy train with the top left of its 108 x 44 box at x, y (moved to whole pixels)."""
        body = art.icon(key) or f'<g transform="translate({ICON_LEFT},3) scale(.8)">{toy()}</g>'
        self.o.append(f'<g transform="translate({round(x)},{round(y)}) scale({s:.4g})">{body}</g>')

    def stops(self, names, x, y, max_w) -> None:
        """The line that the large train follows, stops_height() high: a dot for each stop, and the names of a maximum of 5."""
        chosen, size = _stop_names(names, max_w)
        last = len(names) - 1
        step, mid = max_w / last, y + 20
        small = min(7, step * .3)

        def dot(i, r, ink):
            at = min(max(x + step * i, x + 17), x + max_w - 17)
            self.o.append(f'<circle cx="{at:.1f}" cy="{mid}" r="{r:.1f}" fill="{C[ink]}"/>')
        self.rect(x + 17, mid - 4, max_w - 34, 8, self.fg)
        for i in range(last + 1):
            if i not in chosen:
                dot(i, small, self.fg)
        for i in chosen:
            dot(i, 17 if i == last else 13, self.fg)
        dot(last, 8, self.bg)                       # the end is a ring
        for i, (x0, x1, lines) in chosen.items():
            side = "start" if i == 0 else "end" if i == last else "middle"
            at = x + (x0 if i == 0 else x1 if i == last else (x0 + x1) / 2)
            for n, line in enumerate(lines):
                self.text(at, mid + 20 + size * (.85 + 1.05 * n), line, size, self.fg, anchor=side)

    def caption(self, scene, x, rail, bottom, max_w, name, fact, s):
        """Line and operator, name of the train and one fact, between the rail and `bottom`."""
        if scene.heading:
            size = self.text(x, rail + 14 * s + name * .6, scene.heading, name * .62, self.fg, max_w=max_w,
                             min_size=name * .42)
            rail += size * 1.15
        svg = art.caption(scene.caption, scene.fact, rail_y=rail, bottom=bottom, x=x, max_w=max_w, ink=self.fg,
                          name_size=name, fact_size=fact, rail=14 * s)
        if svg:
            self.o.append(svg)
        else:
            self.text(x, rail + 14 * s + name, scene.caption, name, self.fg, max_w=max_w)

    def done(self):
        return "".join(self.o) + "</svg>"


def stops_height(names, max_w) -> int:
    """The height of Canvas.stops: the dots, and one or two lines of words. 0 if there are no stops."""
    return (46 + 32 * max(len(lines) for *_, lines in _stop_names(names, max_w)[0].values())) if names else 0


def short_name(station: str) -> str:
    """The name that people say: "St Pancras", but "London Bridge" stays."""
    name = station.replace(" Tram Stop", "").replace(" International", "")
    rest = name.removeprefix("London ")
    return name if rest.split(" ")[0] in ("Bridge", "Fields", "Road", "City") else rest


def _stop_names(names, max_w) -> tuple[dict, float]:
    """({number of the stop: (left, right, its lines)}, size of the letters): as many names as there is room for."""
    last = len(names) - 1
    for many in range(min(5, last + 1), 1, -1):
        for size in (31, 28):
            out, end = {}, -99.0
            for i in (round(n * last / (many - 1)) for n in range(many)):
                lines = wrap(short_name(names[i]), size, max_w / (many - 1) - 18)
                w, at = max(width(t, size) for t in lines), max_w * i / last
                x0 = 0 if i == 0 else max_w - w if i == last else at - w / 2
                if len(lines) > 2 or x0 < end + 18 or x0 < 0 or x0 + w > max_w + .5:
                    break
                out[i], end = (x0, x0 + w, lines), x0 + w
            else:
                return out, size
    out = {}
    for i in (0, last):
        name = fit(short_name(names[i]), 28, max_w / 2 - 20, 28)[0]
        w = width(name, 28)
        out[i] = (0, w, [name]) if i == 0 else (max_w - w, max_w, [name])
    return out, 28


def _title(c: Canvas, scene: Scene, x, top, max_w, size) -> float:
    """Station name on one line, or on two lines if it is long. Returns the lowest ink."""
    def low(text, sz):              # letters such as "y" go below the line
        return sz * (.215 if set(text) & set("gjpqy,") else .08)
    sp = -.02
    if width(scene.title, size, True, sp) <= max_w or " " not in scene.title or \
            size * max_w / width(scene.title, size, True, sp) > size * .62:
        used = c.text(x, 0, scene.title, size, c.fg, max_w=max_w, min_size=size * .5, spacing=sp)
        base = top + used * .74
        c.o[-1] = c.o[-1].replace('y="0.0"', f'y="{base:.1f}"', 1)
        return base + low(scene.title, used)
    words = scene.title.split()
    cut = min(range(1, len(words)), key=lambda i: max(width(" ".join(words[:i]), 1), width(" ".join(words[i:]), 1)))
    lines = [" ".join(words[:cut]), " ".join(words[cut:])]
    s = min(size * .72, *(size * max_w / width(t, size, True, sp) for t in lines))
    s = max(s, size * .4)
    for i, t in enumerate(lines):
        c.text(x, top + s * (.74 + i * .95), t, s, c.fg, max_w=max_w, min_size=s * .7, spacing=sp)
    return top + s * 1.69 + low(lines[1], s)


WIDE = 190                      # from this height, the special train has the full width of the box


def _fit_train(key, w, h):
    """The number of coaches that uses a box of w x h best. Returns (score, scale, coaches, height that the train needs)."""
    t = art.whole(key)
    if t is None:                       # no drawing: the simple train
        s = min((w - 28) / 1000, (h - 14) / 400)
        return s, s, 0, 400 * s + 14
    found = []
    for n in range(1 if t.most else 0, t.most + 1):
        s = min((w - 28) / t.length(n), (h - 14) / (396 - t.top))
        fill = t.length(n) * s / (w - 28)
        found.append((s * fill ** .7, s, n, (396 - t.top) * s + 14))        # large, and not much empty room at the ends
    return max(found)


def _picture(c: Canvas, key, x, y, w, h, back):
    """A complete train in the middle of a coloured box. The rail goes from edge to edge."""
    c.rect(x, y, w, h, "PAPER" if c.gray else back, 12)
    _, s, n, need = _fit_train(key, w, h)
    t = art.whole(key)
    body = art.side_view(key, n, s < .4) if t else f'<g transform="translate(0,-20) scale(10)">{toy()}</g>'
    long = t.length(n) if t else 1000
    left = x + (w - long * s) / 2
    if (c.w, c.h) == (1200, 1600):      # the frame: no smooth edges, so that thin lines stay one ink
        body = f'<g shape-rendering="crispEdges">{body}</g>'
    body = c.halo(body, s)
    rail = f'<rect x="{(x - left) / s:.0f}" y="382" width="{w / s:.0f}" height="14" fill="{C["INK"]}"/>'
    c.train(key, left, y + h - 6 - (h - need) * .4, s, (x, y, w, h, 12), rail + body)


def _special(c: Canvas, sp, x, y, w, h, least=0):
    """Black box with the next special train: text above a wide picture, or beside it if the box is low.
    least: smallest usual size of the label; the other texts are in proportion."""
    x, y, w, h = round(x), round(y), round(w), round(h)
    label, key = sp.label, art.for_special(sp.art)
    c.rect(x, y, w, h, "INK", 18)
    fh = round(min(40, h * .18)) if sp.line else 0          # a line at the bottom for the fact
    if sp.line:
        c.text(x + 26, y + h - fh * .3, sp.line, fh * .66, "WHITE", bold=False, max_w=w - 52, min_size=16)
    wide, small = h >= WIDE, 0
    h -= fh
    # The widest picture beside the texts for which the texts are not cut.
    texts = ((label, .29, .17, .12, "YELLOW", True), (sp.title, .58, .25, .17, "WHITE", True), (sp.detail, .84, .2, .15, "WHITE", False))
    pic = next((p for p in (.6, .55, .5, .45, .4) if all(width(t, h * low, bold) <= w * (1 - p) - 60 for t, _, _, low, _, bold in texts)), .36) * w
    if not wide and h >= 116:           # a low box: also above the picture, if the train is then much larger
        wide = _fit_train(key, w - 16, h - 66)[1] > 1.15 * _fit_train(key, pic, h - 16)[1]
        small = 58 if wide else 0
    if wide:
        full, h = h, min(h, 270)            # in a high box, only the picture gets higher
        top = small or max(round(h * .32), 68 if sp.line else 0)
        least = max(least, small * .33)
        need = _fit_train(key, w - 16, h - top - 8)[3]
        k = max(1, min(1.3, (h - 8 - need) / top))          # a long train is not so high: larger text
        top = round(top * k)
        c.text(x + 26, y + top * .40, label, max(h * .088, least) * k, "YELLOW", max_w=w - 52)
        c.text(x + 26, y + top * .83, sp.title, max(h * .135, least * 1.45) * k, "WHITE", max_w=w * .47, min_size=h * .1)
        c.text(x + w - 26, y + top * .83, sp.detail, max(h * .108, least * 1.2) * k, "WHITE", bold=False, anchor="end",
               max_w=w * .53 - 72, min_size=max(h * .08, 14))
        _picture(c, key, x + 8, y + top, w - 16, full - top - 8, "YELLOW")
    else:
        s = _fit_train(key, pic, h - 16)[1]
        t = art.whole(key)
        if t and not t.most:
            pic = min(pic, t.length(0) * s + 28)
        pic = round(pic)
        for text, base, size, low, ink, bold in texts:
            c.text(x + 32, y + h * base, text, h * size, ink, bold=bold, max_w=w - pic - 60, min_size=h * low)
        _picture(c, key, x + w - pic - 8, y + 8, pic, h - 16, "YELLOW")


HEAD, ROW, GAP, PAD = 54, 46, 18, 28     # natural heights of the list parts
COL, WORD = 104, 22                      # width of a time, and the size of "late" and "cancelled" behind it


def _list_height(scene: Scene) -> float:
    if not scene.groups:
        return 120
    return sum(HEAD + ROW * len(g.rows) for g in scene.groups) + GAP * (len(scene.groups) - 1) + PAD


def _trim(groups, max_units):
    """Drop rows from the longest groups until the list fits. Returns (rows per group, dropped)."""
    keep = [len(g.rows) for g in groups]
    dropped = 0

    def units():
        return sum(HEAD + ROW * k for k in keep) + GAP * (len(keep) - 1) + PAD
    while units() > max_units and max(keep) > 1:
        i = max(range(len(keep)), key=lambda j: (keep[j], j))
        keep[i] -= 1
        dropped += 1
    while units() > max_units and len(keep) > 1:
        dropped += keep.pop()
    return keep, dropped


def _list(c: Canvas, scene: Scene, x, y, w, h, least=.64):
    """least: the smallest size of the text. With less room, there are fewer rows."""
    c.box(x, y, w, h)
    if not scene.groups:
        c.text(x + w / 2, y + h / 2 + 12, scene.empty_text, 34, "INK", anchor="middle", max_w=w - 60)
        return
    k = max(least, min(1.15, h / _list_height(scene)))
    keep, dropped = _trim(scene.groups, h / k + .5)
    if dropped:
        keep, dropped = _trim(scene.groups, h / k - 30)
    used = (sum(HEAD + ROW * n for n in keep) + GAP * (len(keep) - 1) + PAD + (30 if dropped else 0)) * k
    yy = y + PAD / 2 * k + (h - used) / 2
    left, right = x + 30, x + w - 30
    for g, n in zip(scene.groups, keep):
        c.text(left, yy + 32 * k, g.station, 38 * k, "INK", max_w=right - left)
        c.rect(left, yy + 42 * k, right - left, 4, "INK")
        yy += HEAD * k
        for r in (_spread(g.rows[:n], min(4, _slots(left, right, k)), n) if g.lines else g.rows[:n]):
            _row(c, r, left, right, yy + 32 * k, k)
            yy += ROW * k
        yy += GAP * k
    if dropped:
        c.text(left, yy + 10 * k, f"and {dropped} more destination{'s' if dropped > 1 else ''}", 24 * k, "INK", bold=False)


def _cost(t) -> float:
    """The width of a time in columns: a time with "late" or "cancelled" behind it uses more than one."""
    return 1 + ((width(t.word, WORD) + 8) / COL if t.word else 0)


def _pack(times, size: float) -> list[list]:
    """The times in lines of `size` columns."""
    out, used = [[]], 0.0
    for t in times:
        if out[-1] and used + _cost(t) > size + .01:
            out.append([])
            used = 0
        out[-1].append(t)
        used += _cost(t)
    return out


def _shown(times, slots: float) -> tuple[list, int]:
    """(the times that fit, how many more there are). The number of the others uses one column."""
    if sum(map(_cost, times)) <= slots + .01:
        return times, 0
    n = len(times) - 1
    while n > 1 and sum(map(_cost, times[:n])) + 1 > slots + .01:
        n -= 1
    n = max(1, n)
    return times[:n], len(times) - n


def _time(c: Canvas, t, x, base, size, k) -> float:
    """One time that starts at column x, and its word. Returns the x of the next column."""
    right, ink = x + COL * k, "RED" if t.word else "INK"
    c.text(right, base, t.text, size, ink, anchor="end")
    if t.cancelled:
        tw = width(t.text, size)
        c.rect(right - tw - 4, base - 13 * k, tw + 8, 4, "INK")
    if t.word:
        c.text(right + 8 * k, base, t.word, WORD * k, ink)
    return x + _cost(t) * COL * k


def _slots(left, right, k) -> int:
    """How many times _row can show."""
    return max(1, min(6, int((right - left - 104 * k - min(330 * k, (right - left) * .35)) // (104 * k))))


def _spread(rows, size: int, lines: int) -> list:
    """`lines` lines at most for these rows: a row with more than `size` times goes on into the free lines.
    The last line of a row keeps all its other times, and shows how many there are."""
    packs = [_pack(r.times, size) for r in rows]
    want = [len(p) if r.times else 0 for p, r in zip(packs, rows)]
    got = [1] * len(rows)
    free = lines - len(rows)
    while free > 0 and any(g < w for g, w in zip(got, want)):
        for i in range(len(rows)):
            if free > 0 and got[i] < want[i]:
                got[i] += 1
                free -= 1
    out = []
    for r, g, pack in zip(rows, got, packs):
        for n in range(g):
            times = [t for p in pack[n:] for t in p] if n == g - 1 else pack[n]
            out.append(r if g == 1 else replace(r, times=times) if n == 0 else replace(r, destination="", art="", times=times))
    return out


def _first(rows, n: int) -> list:
    """The first n rows. A line without a train and without times ("No trains to ... today") is never cut."""
    notes = [r for r in rows if not r.times and not r.art]
    if len(rows) <= n or not notes:
        return rows[:n]
    return [r for r in rows if r not in notes][:max(0, n - len(notes))] + notes[:n]


def _row(c: Canvas, r, left, right, base, k):
    """One destination and its times. k: size of the text and the columns."""
    z = min(1, (ROW * k - 2) / ICON_H)          # real size; smaller only if the rows are very near
    if r.art:
        c.icon(r.art, left - ICON_LEFT * z, base - 11 * k - ICON_H * z / 2, z)
    col = COL * k
    slots = _slots(left, right, k)
    shown, more = _shown(r.times, slots)
    cells = sum(map(_cost, shown)) + (1 if more else 0)
    room = right - left - 104 * k - max(cells, min(slots, 4)) * col - 14
    c.text(left + 104 * k, base, r.destination, 31 * k, "INK", bold=False, max_w=room, min_size=24 * k)
    x = right - max(cells, min(slots, 4)) * col
    for t in shown:
        x = _time(c, t, x, base, 31 * k, k)
    if more:
        c.text(x + col, base, f"+{more}", 31 * k, "INK", bold=False, anchor="end")


# ---- the layouts with boxes ----------------------------------------------------------
BOX_GAP = 14


def _station_height(rows: int) -> int:
    return HEAD + ROW * rows + PAD


LINES_GAP = 14      # between two stations in one box


def _rows_height(stations: int, lines: int) -> int:
    return PAD + stations * (ROW * lines + LINES_GAP)


def _box_sizes(boxes, room: float, picture: int = 222) -> list[tuple[float, int]]:
    """(height, number of rows) for each box, so that all of them and the gaps fit in `room`.

    Rows go first, then the pictures get lower, and then the text gets smaller."""
    room -= BOX_GAP * (len(boxes) - 1)
    rows = [max(1, len(b.group.rows), b.group.lines) if b.group else
            max(1, min(2, max(max(len(g.rows), g.lines) for g in b.groups))) if b.groups else 0 for b in boxes]
    pic, k = picture, 1.0

    def height(i):
        b = boxes[i]
        return _rows_height(len(b.groups), rows[i]) if b.groups else _station_height(rows[i])

    def total():
        return sum(height(i) * k if n else pic for i, n in enumerate(rows))

    def drop_rows(least):
        nonlocal k
        while total() > room and max(rows) > least:
            k = 1.0                         # there is more room now: normal text
            rows[max(range(len(rows)), key=lambda i: (rows[i], i))] -= 1

    def shrink(least):                      # the text of the station boxes
        nonlocal k
        text = sum(height(i) for i, n in enumerate(rows) if n)
        if text and total() > room:
            k = max(least, min(k, (room - pic * rows.count(0)) / text))

    def lower(least):
        nonlocal pic
        if rows.count(0) and total() > room:
            pic = max(least, min(pic, (room - total()) / rows.count(0) + pic))
    drop_rows(4)
    lower(min(222, picture))
    shrink(.94)
    drop_rows(3)
    lower(WIDE)
    shrink(.86)
    lower(150)
    drop_rows(2)
    lower(140)
    drop_rows(1)
    shrink(.7)
    lower(100)
    return [(height(i) * k if n else pic, n) for i, n in enumerate(rows)]


def _station(c: Canvas, group, empty_text, x, y, w, h, n):
    """White box with one station and its first n destinations."""
    c.box(x, y, w, h)
    k = min(1.25, h / _station_height(n))
    left, right = x + 30, x + w - 30
    yy = y + PAD / 2 * k + (h - _station_height(n) * k) / 2
    more = len(group.rows) - n
    used = 0
    if more > 0:
        label = f"+{more} more"
        used = width(label, 26 * k, False) + 30
        c.text(right, yy + 32 * k, label, 26 * k, "INK", bold=False, anchor="end")
    c.text(left, yy + 32 * k, group.station, 38 * k, "INK", max_w=right - left - used)
    c.rect(left, yy + 42 * k, right - left, 4, "INK")
    yy += HEAD * k
    lines = _first(group.rows, n)
    if group.lines:
        lines = _spread(lines, min(4, _slots(left, right, k)), n)
    for r in lines:
        _row(c, r, left, right, yy + 32 * k, k)
        yy += ROW * k
    if not group.rows:
        c.text(left, yy + 32 * k, empty_text, 31 * k, "INK", bold=False, max_w=right - left)


def _station_rows(c: Canvas, groups, empty_text, x, y, w, h, n):
    """White box with more than one station: the name at the left, and n destinations at its right."""
    c.box(x, y, w, h)
    k = min(1.25, h / _rows_height(len(groups), n), w / 820)
    left, right = x + 30, x + w - 30
    name_w = min(270 * k, (right - left) * .3)
    each = (h - PAD) / len(groups)
    col = 104 * k
    for i, g in enumerate(groups):
        top = y + PAD / 2 + each * i
        if i:
            c.rect(left, top - 1.5, right - left, 3, "INK")
        base = top + (each - ROW * k * n) / 2 + 33 * k
        name = short_name(g.station.replace(" Tram Stop", " (tram)"))
        c.text(left, base, name, 33 * k, "INK", max_w=name_w - 10, min_size=18 * k)
        x0 = left + name_w
        dest = x0 + 92 * k
        lines = _first(g.rows, n)
        if g.lines:
            lines = _spread(lines, max(1, min(3, int((right - dest - 190 * k) // col))), n)
        for r in lines:
            if r.art:
                c.icon(r.art, x0 - ICON_LEFT * .75 * k, base - 11 * k - ICON_H * .75 * k / 2, .75 * k)
            slots = max(1, min(3, int((right - dest - 190 * k) // col)))
            times = _pack(r.times, slots)[0]
            at = right - sum(map(_cost, times)) * col
            c.text(dest, base, r.destination, 30 * k, "INK", bold=False, max_w=at - dest - 10, min_size=21 * k)
            for t in times:
                at = _time(c, t, at, base, 30 * k, k)
            base += ROW * k
        if not g.rows:
            c.text(x0, base, empty_text, 27 * k, "INK", bold=False, max_w=right - x0)


def _fact_above(train, w, h, k):
    """Texts on lines above a picture of the full width: (score, height of the texts, size of the fact, lines, line of the train)."""
    room, size = w - 52, 28 * k
    lines = wrap(train.fact, size, room, False)
    if len(lines) > 1 and width(train.fact, size * .85, False) <= room:         # one line, if the letters stay large
        size, lines = size * min(1, room / width(train.fact, size, False)) * .995, [train.fact]
    own = bool(train.line) and not _line_in_header(train, w, k)     # the line always shows
    top = 50 * k + size * 1.18 * len(lines) + 10 + (30 * k if own else 0)
    if h - top < 60:
        return None
    return _fit_train(train.art, w - 16, h - top - 8)[0] * _clear(size), top, size, lines


def _line_in_header(train, w, k):
    """True if the line fits at the right of "TRAIN FACT" and the name."""
    used = width("TRAIN FACT", 23 * k) + 20 * k + width(train.name, 20 * k) + 24 * k
    return width(train.line, 19) <= w - 52 - used


def _fact_beside(train, w, h, pic):
    """Texts at the left of a picture that is `pic` wide: (score, height, sizes of the name and the fact, lines, line of the train)."""
    room, k = w - pic - 60, min(1.2, h / 190)
    title, name = fit(train.name, 34 * k, room, 22 * k)
    where, fact = train.line, 27 * k
    inline = bool(where) and width("TRAIN FACT", 24 * k) + 14 * k + width(where, 17) <= room    # saves a row
    while True:
        lines = wrap(train.fact, fact, room, False)
        used = 30 * k + (name * 1.25 if train.name else 0) + fact * 1.15 * len(lines) + (fact * 1.2 if where and not inline else 0)
        if used <= h - 24 or fact < 15:
            break
        fact *= .95
    s = _fit_train(train.art, pic, h - 16)
    fits = used <= h - 24 and all(width(q, fact, False) <= room for q in lines) and title == train.name \
        and width(where, 16) <= room
    high = .6 + .4 * s[3] / (h - 16)        # not much empty room above the train
    return s[0] * high * _clear(fact) * (1 if fits else .3), used, title, name, fact, lines, ("" if inline else where)


def _clear(size):
    """Letters of 27 pixels are good; smaller letters are possible, but only for a much larger train."""
    return .65 + .35 * min(1.1, size / 27)


def _facts(c: Canvas, train, x, y, w, h):
    """The name and one fact of a train with a picture of the complete train: below the texts, or beside them.

    A long train gets the full width of the box. For one short vehicle, the picture is larger beside the texts."""
    x, y, w, h = round(x), round(y), round(w), round(h)
    c.box(x, y, w, h)
    back = _INK_OF.get(art.background(train.art), "YELLOW")
    above = max(((a, k) for k in (1.3, 1.2, 1.1, 1, .9) if (a := _fact_above(train, w, h, k))), key=lambda q: q[0][0], default=None)
    pics = [round(w * p / 100) for p in range(36, 71, 2)]
    beside, pic = max(((_fact_beside(train, w, h, p), p) for p in pics), key=lambda q: (round(q[0][0], 4), -q[1]))
    if above and above[0][0] >= beside[0]:
        (_, top, size, lines), k = above
        left, right = x + 26, x + w - 26
        c.text(left, y + 37 * k, "TRAIN FACT", 23 * k, "RED")
        at = left + width("TRAIN FACT", 23 * k) + 20 * k
        name, big = fit(train.name, 34 * k, right - at, 20 * k)
        c.text(at, y + 37 * k, name, big, "INK")
        at += width(name, big) + 24 * k
        drop = 0
        if train.line and _line_in_header(train, w, k):
            c.text(right, y + 37 * k, train.line, 25 * k, "RED", anchor="end", max_w=right - at, min_size=19)
        elif train.line:
            c.text(left, y + 67 * k, train.line, 23 * k, "RED", max_w=w - 52, min_size=15)
            drop = 30 * k
        for i, line in enumerate(lines):
            c.text(left, y + drop + 50 * k + size * (.8 + 1.18 * i), line, size, "INK", bold=False, max_w=w - 52)
        _picture(c, train.art, x + 8, y + round(top), w - 16, h - round(top) - 8, back)
        return
    _, used, title, name, fact, lines, where = beside
    left, room, k = x + 30, w - pic - 60, min(1.2, h / 190)
    yy = y + max(12, (h - used) / 2)
    c.text(left, yy + 20 * k, "TRAIN FACT", 24 * k, "RED", max_w=room)
    if train.line and not where:        # the line is on the same row
        at = left + width("TRAIN FACT", 24 * k) + 14 * k
        c.text(at, yy + 20 * k, train.line, 22 * k, "INK", max_w=left + room - at, min_size=15)
    yy += 30 * k
    name_shown = bool(title)
    if name_shown:
        c.text(left, yy + name * .8, title, name, "INK")
    yy += name * 1.25 if name_shown else 0
    if where:
        c.text(left, yy + fact * .7, where, fact * .9, "RED", max_w=room, min_size=15)
        yy += fact * 1.2
    for line in lines:
        c.text(left, yy + fact * .8, line, fact, "INK", bold=False, max_w=room)
        yy += fact * 1.15
    _picture(c, train.art, x + w - pic - 8, y + 8, pic, h - 16, back)


def _box(c: Canvas, scene: Scene, box, x, y, w, h, n):
    if box.groups:
        _station_rows(c, box.groups, scene.empty_text, x, y, w, h, n)
    elif box.group:
        _station(c, box.group, scene.empty_text, x, y, w, h, n)
    elif box.special:
        _special(c, box.special, x, y, w, h, 20)
    else:
        _facts(c, box.train, x, y, w, h)


def _footer(c: Canvas, scene: Scene, x0, x1, y):
    c.text(x0, y, scene.note, 21, c.fg, max_w=(x1 - x0) * .55)
    right = scene.updated
    if scene.battery is not None:
        right += f" · Battery {scene.battery}%" + (" · charge me!" if scene.battery_low else "")
    c.text(x1, y, right, 21, c.fg, anchor="end")


def _words(c: Canvas, scene: Scene, x, top, bottom, max_w):
    """The words below the large train: a large first line, the other lines, and one fact."""
    head, *rest = scene.sentence.split("\n")
    if head == "Train fact":
        return _fact_words(c, scene, rest, x, top, bottom, max_w)
    way = stops_height(scene.stops, max_w)
    k = 1.0
    while True:
        fact = wrap(scene.fact, 42 * k, max_w, True) if scene.fact else []
        used = (100 + 58 * len(rest) + (16 + 50 * len(fact) if fact else 0)) * k + way
        if used <= bottom - top or k < .5:
            break
        k *= .95
        if way and k < .7:              # no room: the words are more important than the stops
            way, k = 0, 1.0
    y = top + max(0, (bottom - top - used) / 2)
    c.text(x, y + 76 * k, head, 84 * k, c.fg, max_w=max_w, min_size=48 * k)
    y += 100 * k
    for line in rest:
        c.text(x, y + 42 * k, line, 48 * k, c.fg, bold=c.dots, max_w=max_w, min_size=30 * k)
        y += 58 * k
    if way:
        c.stops(scene.stops, x, y + 6, max_w)
        y += way
    y += 16 * k
    for line in fact:
        c.text(x, y + 38 * k, line, 42 * k, c.fg, max_w=max_w)
        y += 50 * k


def _fact_words(c: Canvas, scene: Scene, details, x, top, bottom, max_w):
    """A train fact in the large area: "Train Fact:" and the fact in one large size, then the train, smaller."""
    k = 1.0
    while True:
        fact = wrap(f"Train Fact: {scene.fact}", 68 * k, max_w, True)
        used = (80 * len(fact) + 16 + 48 * len(details)) * k
        if used <= bottom - top or k < .5:
            break
        k *= .95
    y = top + max(0, (bottom - top - used) / 2)
    for line in fact:
        c.text(x, y + 62 * k, line, 68 * k, c.fg, max_w=max_w)
        y += 80 * k
    y += 16 * k
    for line in details:
        c.text(x, y + 36 * k, line, 40 * k, c.fg, bold=c.dots, max_w=max_w, min_size=28 * k)
        y += 48 * k


def _portrait(scene: Scene, w, h, levels=0) -> str:
    """The frame and tall screens. The mount of a picture frame hides the edges: only the background
    and the end of the large train go into the margin."""
    c = Canvas(w, h, scene, levels)
    top = scene.frame_margin
    m = round(top * .7)
    x1, inner = w - m, w - 2 * m
    if scene.sentence:              # the train is at the top, all the words are below it
        base = top
    else:
        base = _title(c, scene, m, top, inner, w * .125)
        base += w * .036
        c.text(m + 2, base, scene.subtitle, w * .033, c.fg, max_w=inner - 2, min_size=w * .024)
    foot = h - top - 6                  # 6: for letters that go below the line
    _footer(c, scene, m, x1, foot)
    y = foot - 28
    way = stops_height(scene.stops, inner)
    if scene.boxes:
        few = len(scene.boxes) < 4          # fewer boxes: a larger train and larger pictures
        least = w * (.28 if few else .25) + (h - w * 4 / 3) * .25      # for the train; a tall screen has more
        head = 40 if scene.heading else 0
        words = 296 + way if scene.sentence else 134 + head     # room for the text below the train
        room = y - base - 20 - words - least - BOX_GAP
        # A train fact at the top has the large picture: here the station lists get the room.
        about = scene.sentence.startswith("Train fact\n")
        sizes = _box_sizes(scene.boxes, room, 150 if about else 260 if few else 222)
        # A special box with a fact is higher by the fact line; the large train gets a little smaller.
        spare = y - sum(bh for bh, _ in sizes) - BOX_GAP * (len(sizes) - 1) - 14 - base - 20 - words - .72 * 396
        extra = max(0, min(46, spare / max(1, sum(1 for b in scene.boxes if b.special and b.special.line))))
        sizes = [(bh + (extra if b.special and b.special.line else 0), n) for b, (bh, n) in zip(scene.boxes, sizes)]
        y -= sum(h for h, _ in sizes) + BOX_GAP * (len(sizes) - 1)
        yy = y
        for box, (bh, n) in zip(scene.boxes, sizes):
            _box(c, scene, box, m, yy, inner, bh, n)
            yy += bh + BOX_GAP
        y -= 14
    else:       # from the bottom: the special train, then the train list above it
        if scene.special:
            sh = 222
            _special(c, scene.special, m, y - sh, inner, sh)
            y -= sh + 14
        if scene.show_list:
            # A full list gets smaller before the train does (the train keeps 180 pixels if possible).
            free = y - base - 20 - 134 - 180 - 14
            lh = max(120.0, min(_list_height(scene), h * .385, max(free, h * .25)))
            _list(c, scene, m, y - lh, inner, lh)
            y -= lh + 14
    # The train takes all the room that is left.
    room = y - base - 20
    cap = 134 + max(0, min(94, (room - 440) * .3))      # more room: larger text
    cap += 40 if scene.heading else 0
    if scene.sentence:
        cap = max(170, min(300 + way + max(0, min(90, (room - 700) * .3)), room - .34 * 396))   # little room: smaller words
    s = _most_scale(scene.art, c.w - m, max(.2, min(1.5, (room - cap) / 396)))
    spare = room - cap - 396 * s
    rail = base + 20 + spare * .55 + 396 * s
    c.large(scene.art, m + 14 * s, rail, s)             # 14: a drawing can start at x = -14
    big = cap >= 170
    if scene.sentence:
        _words(c, scene, m, rail + 14 * s, y - 4, inner)
    else:
        c.caption(scene, m, rail, y - 4 - spare * .25, inner, 74 if big else 52, 50 if big else 37, s)
    return c.done()


def _most_scale(key, width, s) -> float:
    """A long front (engine and coach) is made smaller, so that the coach is in the picture too."""
    own = art.drawing(key)
    t = own and art.whole(own.folder)
    return min(s, width / t.view) if t and t.view else s


def _landscape(scene: Scene, w, h) -> str:
    c = Canvas(w, h, scene)
    m = 70
    split = scene.show_list or bool(scene.boxes)
    left_w = 860 if split else w - 2 * m
    base = _title(c, scene, m, 52, left_w, 165 if split else 190)
    base += 42
    c.text(m + 2, base, scene.subtitle, 38, c.fg, max_w=left_w, min_size=28)
    way = stops_height(scene.stops, w - 2 * m) if len(scene.boxes) < 4 else 0     # it is below the name and the fact
    if scene.special and h - 190 - way - 396 * .74 - 34 - 140 < base + 20:
        way = 0                     # the special train needs the room
    rail = h - 190 - way
    # A long list gets more room, and then the train is a little smaller.
    s = max(.74, min(.93, (rail - 78 - .72 * _list_height(scene)) / 396)) if split else 1.02
    if scene.boxes:
        s = .80 if len(scene.boxes) < 4 and not way else .74
    if way and scene.special:
        s = min(s, (rail - 34 - 140 - base - 20) / 396)
    s = _most_scale(scene.art, w - m, s)
    top = rail - 396 * s
    c.large(scene.art, m - 14, rail, s)
    if scene.boxes:                 # box 1 is above the train, the others are at the right
        first, *others = scene.boxes
        room = min(230, top - 34 - base - 20)
        (sh, n), = _box_sizes([first], room)
        _box(c, scene, first, m - 10, top - 34 - sh, left_w if others else w - 2 * m + 20, sh, n)
        if others:
            room = top - 44 - 34
            sizes = _box_sizes(others, room)
            spare = (room - sum(h for h, _ in sizes) - BOX_GAP * (len(sizes) - 1)) / len(sizes)
            yy = 44
            for box, (bh, n) in zip(others, sizes):
                _box(c, scene, box, 990, yy, w - 990 - 50, bh + spare, n)
                yy += bh + spare + BOX_GAP
    elif split:
        _list(c, scene, 990, 44, w - 990 - 50, top - 44 - 34 if scene.groups else 170)
    if scene.special:
        sh = min(212, top - 34 - base - 20)         # a long station name leaves less room
        if sh < WIDE:
            sh = 140
        _special(c, scene.special, m - 10, top - 34 - sh, left_w if split else 900, sh)
    c.caption(scene, m, rail, h - 58 - way, w - 2 * m, *((40, 28) if scene.heading else (48, 36)), s)
    if way:
        c.stops(scene.stops, m, h - 52 - way, w - 2 * m)
    _footer(c, scene, m, w - m, h - 20)
    return c.done()


def svg(scene: Scene | Night, w: int, h: int, levels: int = 0) -> str:
    small = compact.fits(w, h)
    if isinstance(scene, Night):
        return night.svg(compact.night(scene, w, h) if small else scene, w, h, FONT)
    if small:
        return compact.svg(scene, w, h, levels)
    return _portrait(scene, w, h, levels) if h > w else _landscape(scene, w, h)


from . import compact  # noqa: E402  (it uses the parts above)
