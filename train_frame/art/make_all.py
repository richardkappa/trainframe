#!/usr/bin/env python3
"""python3 make_all.py --batch 1-example [folder ...]   Make the files of one batch (or only the named trains).
python3 make_all.py [folder ...]                     The same for the drawings of all the batches.

Each train gets 8 files in art/<folder>/ (9 with strip.svg). --batch also makes batches/<batch>/sheet.png.
It changes nothing else, so several people can use it at the same time.
"""
import argparse, os, random, re, subprocess
from PIL import Image, ImageDraw, ImageFont
from trainart import C, artdata, poster_svg, raster, six_colour, blended, caption_svg, pick_fact
import batch_art, trains
from icons import icon_svg
HERE = os.path.dirname(os.path.abspath(__file__))
P_RAIL, L_RAIL = 1240, 868                                   # y of the rail in the two pictures
CUT_W = 1200                                                  # width of the cut-out, pixels

def vector(name, art):
    """The pictures as text: {"portrait": a function, "landscape", "cutout", "icon", "strip"}."""
    fn, title, bg, ink, (ps, px), (ls, lx), x0, x1 = art.TRAINS[name]
    body = fn(); line = artdata.trains()[name]
    try: name_, fact = pick_fact(artdata.subject(name), rng=random.Random(name), operator=next(iter(line.get("operators") or [""])))   # the same example fact each time
    except KeyError: name_, fact = title, ""
    cap, _ = caption_svg(name_, fact, P_RAIL, 1560, 92, 1016, ink, 82, 54, rail=12*ps)
    def portrait(k=1, crisp=False):
        return poster_svg(body, bg, (1200, 1600), ps, px, P_RAIL-384*ps, title, ink, k=k, crisp=crisp, extra=cap)
    cap_l, _ = caption_svg(name_, fact, L_RAIL, 1052, 122, 1676, ink, 66, 44, rail=12*ls)
    landscape = poster_svg(body, bg, (1920, 1080), ls, lx, L_RAIL-384*ls, title, ink, (122, 236), 180, 1500, extra=cap_l)
    # cut-out: no background, no next vehicle, no rail (rail() is always the first shape)
    s = CUT_W/(x1-x0); trains.FOLLOW = False; cut = fn().replace(rail_of(body), ""); trains.FOLLOW = True
    cutout = poster_svg(cut, None, (CUT_W, round(424*s)), round(s, 5), round(-x0*s, 2), round(34*s, 2))
    out = {"portrait": portrait, "landscape": landscape, "cutout": cutout}
    if name in art.TOYS: out["icon"] = icon_svg(art.TOYS[name])      # a steam engine has no icon
    if name in art.STRIPS: out["strip"] = strip(body)
    return out

def make(name, art):
    v = vector(name, art); d = f"{HERE}/{name}"; os.makedirs(d, exist_ok=True); portrait = v["portrait"]
    for kind, svg in {**v, "portrait": portrait()}.items():
        with open(f"{d}/{kind}.svg", "w") as f: f.write(svg)
    raster(portrait()).convert("RGB").save(f"{d}/portrait.png")
    raster(v["landscape"]).convert("RGB").save(f"{d}/landscape.png")
    six_colour(portrait).save(f"{d}/portrait-six-colour.png")
    raster(v["cutout"]).save(f"{d}/cutout.png")

# Special trains also get strip.svg: the complete train for the wide special-train box. It is about
# a quarter of the poster size, so thin lines are thicker and small dotted inks become solid inks.
SOLID = {"ROOF": "WHITE", "SHINE": "WHITE", "GLASS": "BAND", "STEEL": "BAND", "ORANGE": "YELLOW"}

def strip(body):
    for a, b in SOLID.items(): body = body.replace(C[a], C[b])
    body = re.sub(r'stroke-width="([\d.]+)"', lambda m: f'stroke-width="{max(5.6, float(m[1])):g}"', body)
    return poster_svg(body, None, (1100, 160), .36, 14, 14)

def rail_of(body): return body[:body.index("/>")+2]

def sheet(names, out, cols=5):
    """All the trains of a batch on one picture, to look at them."""
    names = [n for n in names if os.path.exists(f"{HERE}/{n}/portrait.png")]
    f = subprocess.run(["fc-match", "-f", "%{file}", "TeX Gyre Heros:bold"], capture_output=True, text=True).stdout
    f = ImageFont.truetype(f, 24); cols = min(cols, max(1, len(names)))
    s = Image.new("RGB", (cols*320+20, -(-len(names)//cols)*660+20), "#9aa0ac"); dr = ImageDraw.Draw(s)
    for i, n in enumerate(names):
        x, y = 20+(i % cols)*320, 20+(i//cols)*660
        s.paste(Image.open(f"{HERE}/{n}/portrait.png").resize((300, 400), Image.LANCZOS), (x, y))
        s.paste(Image.open(f"{HERE}/{n}/landscape.png").resize((206, 116), Image.LANCZOS), (x, y+410))
        s.paste(blended(Image.open(f"{HERE}/{n}/portrait-six-colour.png"), 4).resize((87, 116), Image.LANCZOS), (x+213, y+410))
        if os.path.exists(f"{HERE}/{n}/icon.svg"):
            with open(f"{HERE}/{n}/icon.svg") as g: icon = raster(g.read()).resize((108, 44), Image.LANCZOS)
            s.paste("#f3f1ea", (x, y+534, x+300, y+584)); s.paste(icon, (x+4, y+537), icon)
        dr.text((x, y+594), n, font=f, fill="#14161c")
    s.save(out)

if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--batch"); a.add_argument("folders", nargs="*"); a = a.parse_args()
    art = batch_art.load(a.batch)
    for n in a.folders or art.TRAINS: make(n, art); print("made", n)
    if a.batch: sheet(art.TRAINS, f"{HERE}/batches/{a.batch}/sheet.png")
