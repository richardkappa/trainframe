#!/usr/bin/env python3
"""python3 make_poster.py   Make poster-all-trains (every drawing with its name) and poster-specials
(the special trains), each as .svg and .png. If one page is too small, there are more pages:
poster-all-trains is page 1, then poster-all-trains-2 and so on.

A2, 200 dots per inch. A new drawing comes on the poster automatically, under its type in trainframe/categories.py.
"label" in the trains.json of its batch gives the small text. The program stops if something does not fit.
Only one person at a time can use this program: it writes files that all the batches share.
"""
import functools, html, os, re
import batch_art, trains
from trainart import C, FONT, _width, artdata, load_facts, raster
from trainframe import categories

W, H = 3307, 4677
SIDE, TOP, BOTTOM, GAP = 150, 520, 150, 90
SMALLEST = .30                          # smallest scale of the trains; below this, use one more page
SPECIALS = categories.CATEGORIES["steam"]
GROUPS = ["London", "South of England", "Fast trains", "East of England", "Midlands", "Wales and the West", "North of England",
          "Scotland", "Trams and city trains", "Northern Ireland", "Freight and work trains", "Around the world", SPECIALS]
HERE = batch_art.HERE

@functools.lru_cache(maxsize=1)
def all_drawings(): return batch_art.load().TRAINS
def label(m): return artdata.trains()[m].get("label", "")
def name_of(m): return load_facts()[artdata.subject(m)]["name"]

def text(x, y, t, size, ink="INK", anchor="start"):
    return f'<text x="{x:.0f}" y="{y:.0f}" font-family="{FONT}" font-weight="bold" font-size="{size:g}" text-anchor="{anchor}" fill="{C[ink]}">{html.escape(t)}</text>'

def shapes(name, n):
    """One vehicle, no rail. The clip names must be different for each drawing on the page."""
    trains.FOLLOW = False; body = all_drawings()[name][0](); trains.FOLLOW = True
    body = body[body.index("/>")+2:]                            # without the rail of this drawing
    body = re.sub(r'<path d="M-30,389 [^>]*/>', "", body)      # Clan Line has its own long rail
    return re.sub(r'(id="|url\(#)', rf'\g<1>p{n}-', body)

@functools.lru_cache(maxsize=None)
def size(m):
    """x0 and x1 of a drawing, and the width of its text."""
    return (*all_drawings()[m][-2:], max(_width(name_of(m), 46), _width(label(m), 32)))

def layout(s, groups):
    """Rows of (x, name, x0) for the scale s: [(heading, True for the first row of a group, [...])]."""
    rows = []
    for title, members in groups:
        row, x, first = [], SIDE, True
        for m in members:
            x0, x1, tw = size(m); w = max((x1-x0)*s, tw)
            if row and x+w > W-SIDE: rows.append((title, first, row)); row, x, first = [], SIDE, False
            row.append((x, m, x0)); x += w+GAP
        rows.append((title, first, row))
    return rows

def spread(s, row):
    """Use the full width of the page for a row with three or more drawings."""
    if len(row) < 3: return row
    x, m, x0 = row[-1]; end = x+max((size(m)[1]-x0)*s, size(m)[2])
    return [(x+(W-SIDE-end)*i/(len(row)-1), m, x0) for i, (x, m, x0) in enumerate(row)]

def height(s, rows): return sum((130 if t else 0)+440*s+150 for t, _ in rows)

def split(s, groups):
    """Pages of (heading or None, [...]). A group that goes on at the top of a page gets its heading again."""
    pages = [[]]
    for title, first, row in layout(s, groups):
        if pages[-1] and height(s, [*pages[-1], (title if first else None, row)]) > H-TOP-BOTTOM: pages.append([])
        head = title if first or not title else None if pages[-1] else f"{title} (more)"
        pages[-1].append((head, row))
    return pages

def pages_for(groups):
    """(scale, pages) with as few pages as possible, and then the largest scale."""
    widest = max(size(m)[1]-size(m)[0] for _, g in groups for m in g)
    scales = [s/1000 for s in range(1000, 199, -2) if widest*s/1000 <= W-2*SIDE and 130+440*s/1000+150 <= H-TOP-BOTTOM]
    count = len(split(SMALLEST, groups))
    return next((s, p) for s in scales if len(p := split(s, groups)) <= count)

def poster_pages(title, groups):
    """The SVG text of each page."""
    s, pages = pages_for(groups); total = sum(len(g) for _, g in groups); out, n = [], 0
    for number, rows in enumerate(pages, 1):
        spare = (H-TOP-BOTTOM-height(s, rows))/len(rows)
        if len(pages) > 1: spare = min(spare, 160)               # the last page can be almost empty
        count = f"{total} drawings"+(f", page {number} of {len(pages)}" if len(pages) > 1 else "")
        o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="{C["IVORY"]}"/>',
             f'<rect width="{W}" height="400" fill="{C["BLUE"]}"/>', text(SIDE, 285, title, 250, "WHITE"),
             text(W-SIDE, 285, count, 76, "WHITE", "end")]
        y = TOP
        for head, row in rows:
            if head: o.append(text(SIDE, y+62, head, 84, "RED")); y += 130
            rail = y+440*s-12*s
            o.append(f'<rect x="{SIDE}" y="{rail:.1f}" width="{W-2*SIDE}" height="{12*s:.1f}" fill="{C["INK"]}"/>')
            for x, m, x0 in spread(s, row):
                n += 1
                o.append(f'<g transform="translate({x-x0*s:.1f},{rail-384*s:.1f}) scale({s})">{shapes(m, n)}</g>')
                o.append(text(x, rail+68, name_of(m), 46)); o.append(text(x, rail+108, label(m), 32, "STEEL"))
            y += 440*s+150+spare
        out.append("".join(o)+"</svg>")
    assert n == total
    print(title, "-", total, "drawings,", len(pages), "pages, scale", s)
    return out

def groups_of(members):
    """[(heading, [folders])]. The headings are the types that the user can select in the app."""
    of = {m: categories.category(m) for m in members}
    found = [(words, [m for m in members if of[m] == key]) for key, words in categories.CATEGORIES.items()]
    return [(g, m) for g, m in found if m]

def on_poster(): return [m for m in all_drawings() if artdata.trains()[m].get("key") != artdata.PLAIN]

def save(file, svgs):
    for old in os.listdir(HERE):                                # pages of a longer poster
        if re.fullmatch(rf"{file}-\d+\.(svg|png)", old): os.remove(f"{HERE}/{old}")
    for i, svg in enumerate(svgs, 1):
        path = f"{HERE}/{file}"+(f"-{i}" if i > 1 else "")
        with open(path+".svg", "w") as f: f.write(svg)
        raster(svg).convert("RGB").save(path+".png", dpi=(200, 200))

if __name__ == "__main__":
    groups = groups_of(on_poster())
    save("poster-all-trains", poster_pages("All our trains", groups))
    save("poster-specials", poster_pages(SPECIALS, [(None, m) for g, m in groups if g == SPECIALS]))
