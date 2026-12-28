#!/usr/bin/env python3
"""Makes options.png (all ten options) and svg/option-NN-<train>.svg. Run: python3 make_sheet.py"""
import os
from PIL import Image
from icons import C, FONT, H, LIVERY, OPTIONS, W, icon_svg
from trainart import raster, six_colour
HERE = os.path.dirname(os.path.abspath(__file__))
ROWS = [("class378-overground", "Clapham Junction", "15:04", "15:19", "15:34"),
        ("class377-southern", "Brighton", "15:15", "15:45", ""),
        ("class465-southeastern", "Dartford", "15:06", "15:21", "15:36"),
        ("class700-thameslink", "Bedford", "15:12", "15:27", "15:42"),
        ("clan-line", "Steam special", "10:55", "", "")]
CW, CH, HEAD = 1180, 790, 130
def text(x, y, t, size, ink="INK", bold=False, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" {"font-weight=\"bold\"" if bold else ""} '
            f'text-anchor="{anchor}" fill="{C[ink]}">{t.replace("&", "&amp;")}</text>')
def page(body, w, h, bg="WHITE"):
    return six_colour(lambda k, crisp: f'<svg xmlns="http://www.w3.org/2000/svg" width="{w*k}" height="{h*k}" viewBox="0 0 {w} {h}" '
        f'shape-rendering="crispEdges"><rect width="{w}" height="{h}" fill="{C[bg]}"/>{body}</svg>')
def at(x, y, s, k=1): return f'<g transform="translate({x},{y}) scale({k})">{s}</g>'
def rows(n, trains=ROWS):
    b = ""
    for i, (t, dest, *times) in enumerate(trains):
        y = i*48+2; b += at(4, y, icon_svg(n, t))+text(128, y+34, dest, 34)
        for j, q in enumerate(times): b += text(655+j*109, y+34, q, 34, bold=True)
    return page(b, 1080, 48*len(trains)+2)
def special(n):
    """The thumbnail in the black special-train band, at its real size."""
    s = 2.7; return page(f'<rect x="0" y="0" width="332" height="138" rx="14" fill="{C["INK"]}"/><rect x="8" y="6" width="316" height="126" rx="9" fill="{C["CREAM"]}"/>'
                         +at(166-W*s/2, 69-H*s/2, icon_svg(n, "clan-line"), s), 332, 138)
def cell(n):
    im = Image.new("RGB", (CW, CH), (232, 232, 232))
    head = raster(f'<svg xmlns="http://www.w3.org/2000/svg" width="{CW}" height="150"><rect x="0" y="0" width="190" height="140" rx="22" fill="{C["INK"]}"/>'
                  +text(95, 113, str(n), 120, "YELLOW", True, "middle")+text(220, 100, OPTIONS[n][0], 82, bold=True)+'</svg>')
    im.paste(head, (30, 24), head); r = rows(n); im.paste(r, (50, 510))
    for i in range(5):                                      # enlarge the same printed pixels, 3 times
        q = r.crop((4, i*48+2, 4+W, i*48+2+H)).resize((W*3, H*3), Image.NEAREST)
        im.paste(q, (50+i % 3*370, 190+i//3*152))
    im.paste(special(n), (50+2*370, 339)); return im
if __name__ == "__main__":
    sheet = Image.new("RGB", (CW*2+60, HEAD+(CH+20)*5), (150, 154, 160))
    t = raster(f'<svg xmlns="http://www.w3.org/2000/svg" width="{sheet.width}" height="{HEAD}">'+text(30, 82, "Small trains: choose a number", 74, bold=True)
               +text(sheet.width-30, 52, "Top: 3 times larger, and the special train box.", 34, anchor="end")+text(sheet.width-30, 98, "Bottom: real size in the list.", 34, anchor="end")+'</svg>')
    sheet.paste(t, (0, 0), t)
    for n in OPTIONS: sheet.paste(cell(n), (20+(n-1) % 2*(CW+20), HEAD+(n-1)//2*(CH+20)))
    sheet.save(os.path.join(HERE, "options.png"))
    os.makedirs(os.path.join(HERE, "svg"), exist_ok=True)
    for n in OPTIONS:
        for f in LIVERY:
            with open(os.path.join(HERE, "svg", f"option-{n:02}-{f}.svg"), "w") as o:
                o.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W*4}" height="{H*4}" viewBox="0 0 {W} {H}">{icon_svg(n, f)}</svg>')
