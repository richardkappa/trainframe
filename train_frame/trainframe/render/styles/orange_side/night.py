"""The night picture of this style: dark blue sky, a moon, and three trains that go left, right and left."""
from __future__ import annotations

import re

from ... import art
from ...text import escape, fit
from .inks import C

SKY, EDGE = "NAVY", "WHITE"
STARS = ((.06, .30), (.30, .10), (.47, .62), (.55, .18), (.66, .78), (.93, .95), (.985, .15))      # in the title area


def _edge(body: str, units: float) -> str:
    """The same shapes in one light colour and a little larger: a thin edge, so that dark trains are clear."""
    body = re.sub(r'(fill|stroke)="#[0-9a-f]{6}"', rf'\1="{C[EDGE]}"', body)
    body = re.sub(r'stroke-width="([\d.]+)"', lambda m: f'stroke-width="{float(m[1])+units:g}"', body)
    return f'<g stroke="{C[EDGE]}" stroke-width="{units:g}" stroke-linejoin="round">{body}</g>'


def _star(x, y, r):
    q = r * .28
    return (f'<path d="M{x:.1f},{y-r:.1f} L{x+q:.1f},{y-q:.1f} L{x+r:.1f},{y:.1f} L{x+q:.1f},{y+q:.1f} L{x:.1f},{y+r:.1f} '
            f'L{x-q:.1f},{y+q:.1f} L{x-r:.1f},{y:.1f} L{x-q:.1f},{y-q:.1f}Z" fill="{C["WHITE"]}"/>')


def svg(night, w: int, h: int, font: str) -> str:
    tall = h > w
    top = night.frame_margin if tall else 50
    side = round(top * .7) if tall else 70
    size = w * .1 if tall else 96
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
         f'<rect width="{w}" height="{h}" fill="{C[SKY]}"/>']

    def text(x, y, s, z, ink, anchor="start"):
        o.append(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{font}" font-weight="bold" font-size="{z:.1f}" '
                 f'fill="{C[ink]}" text-anchor="{anchor}">{escape(s)}</text>')
    r = size * .52
    mx, my = w - side - r, top + r
    o.append(f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{r:.1f}" fill="{C["YELLOW"]}"/>'
             f'<circle cx="{mx-r*.45:.1f}" cy="{my-r*.22:.1f}" r="{r*.86:.1f}" fill="{C[SKY]}"/>')
    text(side, top + size * .74, "Night Night", size, "WHITE")
    x0, x1 = side + size * 5.95, mx - r * 1.5
    for a, b in STARS:
        o.append(_star(x0 + a * (x1 - x0), top + b * size, size * (.10 if a in (.30, .66) else .07)))
    first = top + size * 1.25
    foot = h - top - (30 if night.battery_low else 0)
    n = max(1, len(night.trains))
    row = (foot - first) / n
    name = min(46.0, row * .13)
    s = (row - name * 1.75) / 440                  # 440 units: a train with its roof parts, and the rail
    for i, (folder, title) in enumerate(night.trains):
        right = i % 2 == 1
        rail = first + row * i + 396 * s + 30 * s
        body = art.full(folder, right)
        if body:
            shapes = _edge(re.sub(r"<text .*?</text>", "", body), 16) + body
            place = f"translate({w-side-14*s:.1f},{rail-384*s:.1f}) scale({-s:.4f},{s:.4f})" if right \
                else f"translate({side+14*s:.1f},{rail-384*s:.1f}) scale({s:.4f})"
            o.append(f'<g transform="{place}">{shapes}</g>')
        station = night.stations[i] if i < len(night.stations) else ""
        caption, z = fit(f"{title} · {station}" if station else title, name, w - 2 * side, name * .6)
        text(w - side if right else side, rail + 14 * s + name * 1.05, caption, z, "WHITE", "end" if right else "start")
    if night.battery_low:
        text(side, h - top - 6, f"Battery {night.battery}% · charge me!", 24, "YELLOW")
    return "".join(o) + "</svg>"
