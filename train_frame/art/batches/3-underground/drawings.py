"""Batch 3: London Underground and Docklands Light Railway. The shapes are in art/shapes/tube.py and art/shapes/dlr.py."""
from icons import WB, WT, Y0, Y1, _door, _window
from shapes import dlr, tube

def waterloo_city(): return tube.stock1992(front="STEEL")
def jubilee(): return tube.stock1995("1996")

# ---- small toy trains, 108 x 44 ----------------------------------------------------
def _tube(p, front, x0=42, top=9, win=(14, 23), door=47):
    """A low train: red doors, white side, blue at the bottom. front: (path, ink) list for the cab."""
    d = f"M87,{top} H34 Q26,{top} 25,{top+5} L22,24 V{Y1} H87Z"
    p.clip(d); p.rect(20, top-1, 107, Y1, "WHITE"); p.rect(20, 28, 107, Y1, "BLUE"); p.path(f"M20,{top-1} H{x0} V{Y1} H20Z", "RED")
    for q, ink in front: p.path(q, ink)
    a, b = win; p.rect(door, top+3, door+14, 32, "RED", 0, 2); p.rect(door+3, a+1, door+6, 23, "WHITE"); p.rect(door+8, a+1, door+11, 23, "WHITE")
    p.rect(66, a, 82, b, "INK", 1); p.path(f"M77,{a+1} h2.5 L{76.5},{b-1} h-2.5Z", "WHITE")
    p.unclip(); p.path(d, w=2)

def toy_1973(p):                               # grey band on the front, white door of the driver
    _tube(p, [("M20,15 H33 V25 H20Z", "INK"), ("M33,8 H46 V28 H33Z", "WHITE"), ("M33,28 H46 V34 H33Z", "BLUE"), ("M36,14 H42 V23 H36Z", "INK")], 33)
def toy_1992(p):                               # red front, large window
    _tube(p, [("M20,13 H31 V24 H20Z", "INK"), ("M34,15 H39 V23 H34Z", "WHITE")])
def toy_wc(p):                                 # black front, red edge
    _tube(p, [("M20,8 H33 V34 H20Z", "INK"), ("M20,13 H30 V23 H20Z", "WHITE"), ("M35,15 H39 V23 H35Z", "WHITE")])
def toy_1995(p):                               # black above, red below, with an angle
    _tube(p, [("M20,8 H36 L31,27 L20,22Z", "INK"), ("M26,13 H31 L29,21 H23Z", "WHITE"), ("M36,15 H40 V23 H35Z", "WHITE")])
def toy_1996(p): toy_1995(p)
def toy_2009(p):                               # black front in a red frame, low windows
    _tube(p, [("M20,12 H33 L31,29 H20Z", "INK"), ("M23,14 H30 L29,21 H22Z", "WHITE"), ("M36,14 H40 V23 H36Z", "WHITE")], win=(17, 23))

def toy_s(p):                                  # a tall train
    d = f"M87,{Y0} H36 Q27,{Y0} 26,8 Q22,18 22,26 V{Y1} H87Z"
    p.clip(d); p.rect(20, Y0, 107, Y1, "WHITE"); p.rect(20, 27, 107, Y1, "BLUE"); p.rect(20, 0, 43, Y1, "RED")
    p.path("M20,7 H34 L32,25 H20Z", "INK"); p.path("M26,9 H32 L30.5,19 H22Z", "WHITE"); p.rect(36, 10, 40, 21, "WHITE", 1)
    _door(p, 47, "RED", 6); _window(p, 68, 82); p.unclip(); p.path(d, w=2)
    p.rect(50, WT, 54, WB, "WHITE"); p.rect(56, WT, 60, WB, "WHITE")

def toy_b92(p):                                # red with a blue wave, straight sloped front
    d = f"M87,{Y0} H29 L22,27 V{Y1} H87Z"
    p.clip(d); p.rect(20, Y0, 107, Y1, "RED"); p.path("M20,22 H34 Q42,20 48,14 V25 Q40,31 20,31Z", "BLUE"); p.path("M60,16 Q68,28 88,27 V31 Q66,33 60,24Z", "BLUE")
    p.path("M20,0 H31 L25,30 H20Z", "INK"); p.path("M34,9 H42 V20 H32Z", "WHITE")
    _door(p, 46, "WHITE", 6); p.rect(68, 9, 82, 20, "WHITE", 1); p.unclip(); p.path(d, w=2)
def toy_b07(p):                                # black glass from end to end
    d = f"M87,{Y0} H36 Q28,{Y0} 27,8 L22,26 V{Y1} H87Z"
    p.clip(d); p.rect(20, Y0, 107, Y1, "RED"); p.rect(34, 8, 107, 22, "INK"); p.path("M30,25 Q40,27 48,22 V33 H30Z", "BLUE"); p.path("M60,24 Q74,31 88,25 V31 Q74,36 60,31Z", "BLUE")
    p.path("M20,0 H33 L27,30 H20Z", "INK"); p.path("M36,10 H44 V20 H35Z", "WHITE")
    _door(p, 46, "WHITE", 6); p.rect(68, 10, 82, 20, "WHITE", 1); p.unclip(); p.path(d, w=2)

SMALL = ((1.70, 50), (1.36, 80))                                    # the same size as the Bakerloo line train
TRAINS = {
    "piccadilly-1973":    (tube.stock1973, "Piccadilly", "CREAM",  "NAVY",  *SMALL, 20, 1858),
    "central-1992":       (tube.stock1992, "Central",    "WHITE",  "RED",   *SMALL, 20, 1752),
    "waterloo-city-1992": (waterloo_city,  "Bank",       "PASTEL", "INK",   *SMALL, 20, 1752),
    "northern-1995":      (tube.stock1995, "Northern",   "IVORY",  "INK",   *SMALL, 20, 1905),
    "jubilee-1996":       (jubilee,        "Jubilee",    "ROOF",   "INK",   *SMALL, 20, 1905),
    "victoria-2009":      (tube.stock2009, "Victoria",   "PASTEL", "NAVY",  *SMALL, 20, 1790),
    "s-stock":            (tube.s_stock,   "Circle",     "YELLOW", "INK",   (1.45, 62), (1.18, 88), 0, 1910),
    "dlr-b92":            (dlr.b92,        "Beckton",    "WHITE",  "BLUE",  (1.45, 62), (1.18, 88), 0, 2834),
    "dlr-b07":            (dlr.b07,        "Lewisham",   "CREAM",  "BLUE",  (1.45, 62), (1.18, 88), 0, 2834),
}
END = (22, 87)
TOYS = {"piccadilly-1973": (toy_1973, *END), "central-1992": (toy_1992, *END), "waterloo-city-1992": (toy_wc, *END),
        "northern-1995": (toy_1995, *END), "jubilee-1996": (toy_1996, *END), "victoria-2009": (toy_2009, *END),
        "s-stock": (toy_s, *END), "dlr-b92": (toy_b92, *END), "dlr-b07": (toy_b07, *END)}
