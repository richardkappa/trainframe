"""The layouts for the small panels (800 x 480 and 960 x 540, in each direction) and for the large panels in landscape.

The drawing areas have more units than a small panel has pixels, so all the parts keep their usual sizes:
1200 x 720 units become 800 x 480 pixels. A small panel shows fewer parts: the large train, its words, and one or
two boxes. The first vehicle is complete, if there is room for it.
"""
from __future__ import annotations

from dataclasses import replace

from ... import art
from ...scene import Box, Scene
from ...text import width, wrap
from . import BOX_GAP, Canvas, _box, _box_sizes, _footer, _list, _list_height, _picture, stops_height
from .inks import C

SMALL_WIDE, SMALL_TALL, LARGE_WIDE = {(1200, 720), (1280, 720)}, {(750, 1250), (720, 1280)}, {(1600, 1200)}


def fits(w, h) -> bool:
    return (w, h) in SMALL_WIDE | SMALL_TALL | LARGE_WIDE


def _margin(margin, w, h) -> int:
    """The edge of a small panel is in proportion, and then smaller again: its usual frame hides less."""
    return margin if (w, h) in LARGE_WIDE else round(margin * .4)


def night(scene, w, h):
    """The night picture: on a small panel in landscape, two larger trains."""
    n = 2 if (w, h) in SMALL_WIDE else 3
    return replace(scene, trains=scene.trains[:n], stations=scene.stations[:n], frame_margin=_margin(scene.frame_margin, w, h))


def _ground(c: Canvas, rail):
    """Black and white: dots only behind the train, because they make small letters unclear."""
    if c.levels == 2:
        c.rect(0, rail, c.w, c.h - rail, "WHITE")
        c.lines = True


def _line(text, size, max_w):
    """One line of text, a little smaller if necessary: (parts, size). Two parts if it is too long."""
    w = width(text, size)
    if w <= max_w:
        return [text], size
    return ([text], size * max_w / w * .998) if w * .74 <= max_w else (wrap(text, size, max_w), size)


def _train(c: Canvas, key, side, top, room, least=0) -> float:
    """The large train in the full width: complete, or its first vehicle and a part of the next one. Returns the y of its rail."""
    own = art.drawing(key)
    t = own and art.whole(own.folder)
    if not t:
        s = min(room / 396, (c.w - 2 * side) / 1000)
        _ground(c, top + 396 * s)
        c.large(key, side, top + 396 * s, s)
        return top + 396 * s
    first = t.view or t.front[1] - t.front[0]
    alone = not (t.back or t.car)
    s = (c.w - 2 * side) / first if alone else (c.w - side) / (first + 60)
    s = min(room / (396 - t.top), s if t.view else max(s, least))
    long = t.length(1 if t.car else 0) * s
    x = (c.w - long) / 2 if long < c.w - 2 * side else side         # a complete train is in the middle
    rail = top + (396 - t.top) * s
    _ground(c, rail)
    c.o.append(f'<rect x="0" y="{rail - 14 * s:.1f}" width="{c.w}" height="{14 * s:.1f}" fill="{C["INK"]}"/>')
    c.large(key, x - t.front[0] * s, rail, s)
    return rail


def _words(c: Canvas, scene: Scene, x, top, bottom, max_w, big=84):
    """The words of the large train: a large line, the other lines, and one fact. They get smaller if there is little room."""
    if scene.sentence:
        head, *rest = scene.sentence.split("\n")
    else:
        head, rest = scene.title, [scene.subtitle, scene.caption]
    way = stops_height(scene.stops, max_w)
    k = 1.0
    while True:
        heads, z = _line(head, big * k, max_w)
        lines = [(t, size) for q in rest if q for parts, size in [_line(q, 42 * k, max_w)] for t in parts]
        fact = wrap(scene.fact, 36 * k, max_w, False) if scene.fact else []
        used = big * k * .98 * len(heads) + 52 * k * len(lines) + (14 + 44 * len(fact) if fact else 0) * k + way
        if used <= bottom - top and len(heads) < 3 and all(width(t, z) <= max_w for t in heads) or k < .5:
            break
        k *= .96
        if way and k < .72:             # no room: the words are more important than the stops
            way, k = 0, 1.0
    y = top + max(0, (bottom - top - used) / 2)
    # Bold lines, because the dots of a background make thin letters unclear.
    rows = [(t, z, big * .98 * k, big * .8 * k, True) for t in heads] + [(t, size, 52 * k, 38 * k, True) for t, size in lines] \
        + [("", way, way, 0, True)] * bool(way) + [("", 0, 14 * k, 0, True)] + [(t, 36 * k, 44 * k, 33 * k, c.dots) for t in fact]
    for t, size, high, base, bold in rows:
        if size and not t:
            c.stops(scene.stops, x, y + 2, max_w)
        if t and y + high <= bottom + 2:
            c.text(x, y + base, t, size, c.fg, bold=bold, max_w=max_w)
        y += high


def _card(c: Canvas, sp, x, y, w, h):
    """The special train in a narrow box: each text has a line of its own, above the picture."""
    c.rect(x, y, w, h, "INK", 18)
    room, foot = w - 52, 40 if sp.line else 8
    c.text(x + 26, y + 34, sp.label, 25, "YELLOW", max_w=room, min_size=18)
    c.text(x + 26, y + 72, sp.title, 36, "WHITE", max_w=room, min_size=26)
    c.text(x + 26, y + 105, sp.detail, 27, "WHITE", max_w=room, min_size=22)
    _picture(c, art.for_special(sp.art), x + 8, round(y + 118), w - 16, round(h - 118 - foot), "YELLOW")
    if sp.line:
        c.text(x + 26, y + h - 13, sp.line, 25, "WHITE", bold=False, max_w=room, min_size=19)


def _trains(c: Canvas, scene: Scene, x, y, w, h, least):
    """The train list. With no trains, a low box is sufficient."""
    if not scene.groups:
        y, h = y + (h - 130) / 2, 130
    _list(c, scene, x, y, w, h, least)


def _parts(scene: Scene):
    """(scene for the train list or None, the other boxes with the most important first)."""
    groups = scene.groups if scene.show_list and not scene.boxes else \
        [g for b in scene.boxes for g in ([b.group] if b.group else b.groups) if g.rows]
    boxes = [b for b in scene.boxes if not b.group and not b.groups]
    if scene.special and not scene.boxes:
        boxes.append(Box(1, special=scene.special))
    boxes.sort(key=lambda b: (not (b.special and b.special.near), b.number))
    empty = scene.show_list if not scene.boxes else any(b.group or b.groups for b in scene.boxes)
    return (replace(scene, groups=groups, boxes=[], special=None) if groups or empty else None), boxes


def _small_wide(c: Canvas, scene: Scene, top, side):
    w, h = c.w, c.h
    foot = h - top + 8
    rail = _train(c, scene.art, side, top, h * .45)
    _footer(c, scene, side, w - side, foot)
    y0, y1 = rail + 24, foot - 30
    trains, boxes = _parts(scene)
    near = boxes and boxes[0].special and boxes[0].special.near
    if not trains and not boxes:
        return _words(c, scene, side, y0, y1, w - 2 * side)
    left = round((w - 2 * side) * .5)
    x, bw = side + left + 26, w - 2 * side - left - 26
    _words(c, scene, side, y0, y1, left)
    if trains and not near:
        _trains(c, trains, x, y0, bw, y1 - y0, .95)
    elif boxes[0].special:
        _card(c, boxes[0].special, x, y0, bw, y1 - y0)
    else:
        _box(c, scene, boxes[0], x, y0, bw, y1 - y0, 0)


def _small_tall(c: Canvas, scene: Scene, top, side):
    w, h = c.w, c.h
    foot = h - top + 4
    rail = _train(c, scene.art, side, top, h * .3, least=w / 1300)
    y0, y1, inner = rail + 20, foot - 32, w - 2 * side
    right = scene.updated + (f" · Battery {scene.battery}%" + " · charge me!" * scene.battery_low if scene.battery is not None else "")
    if scene.note and width(scene.note, 21) + width(right, 21) + 30 > inner:        # two lines
        c.text(side, foot, scene.note, 21, c.fg, max_w=inner)
        foot, y1 = foot - 26, y1 - 26
        c.text(side, foot, right, 21, c.fg, max_w=inner)
    else:
        _footer(c, scene, side, w - side, foot)
    trains, boxes = _parts(scene)
    if boxes:
        bh = 266 if boxes[0].special else 250
        if boxes[0].special:
            _card(c, boxes[0].special, side, y1 - bh, inner, bh)
        else:
            _box(c, scene, boxes[0], side, y1 - bh, inner, bh, 0)
        y1 -= bh + BOX_GAP
    if trains:
        lh = max(130, min(_list_height(trains) * 1.15, (y1 - y0) * .57))
        _list(c, trains, side, y1 - lh, inner, lh, .95)
        y1 -= lh + BOX_GAP
    _words(c, scene, side, y0, y1, inner)


def _large_wide(c: Canvas, scene: Scene, top, side):
    w, h = c.w, c.h
    foot = h - top - 6
    rail = _train(c, scene.art, side, top, h * .36)
    _footer(c, scene, side, w - side, foot)
    y0, y1 = rail + 30, foot - 34
    left = round((w - 2 * side) * .5)
    x, bw = side + left + 24, w - 2 * side - left - 24
    boxes, special = scene.boxes, scene.special
    if not boxes and not special and not scene.show_list:
        return _words(c, scene, side, y0, y1, w - 2 * side)
    low = y1
    if boxes or special:                # box 1 is below the words, the others are at the right
        first = boxes[0] if boxes else Box(1, special=special)
        (bh, n), = _box_sizes([first], 232)
        _box(c, scene, first, side, y1 - bh, left, bh, n)
        low = y1 - bh - BOX_GAP
    _words(c, scene, side, y0, low, left)
    if len(boxes) > 1:
        sizes = _box_sizes(boxes[1:], y1 - y0)
        spare = (y1 - y0 - sum(bh for bh, _ in sizes) - BOX_GAP * (len(sizes) - 1)) / len(sizes)
        y = y0
        for box, (bh, n) in zip(boxes[1:], sizes):
            if box.special and bh + spare > 260:
                _card(c, box.special, x, y, bw, bh + spare)
            else:
                _box(c, scene, box, x, y, bw, bh + spare, n)
            y += bh + spare + BOX_GAP
    elif scene.show_list and not boxes:
        _trains(c, scene, x, y0, bw, y1 - y0, .8)


def svg(scene: Scene, w: int, h: int, levels: int) -> str:
    c = Canvas(w, h, scene, levels)
    top = _margin(scene.frame_margin, w, h)
    side = round(top * .7)
    (_large_wide if (w, h) in LARGE_WIDE else _small_wide if w > h else _small_tall)(c, scene, top, side)
    return c.done()
