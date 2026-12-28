"""The first 29 trains, and the plain train. The shapes are in art/trains.py, art/more_trains.py and art/icons.py."""
import trains as T
from icons import FAST, WB, WT, Y0, Y1, TOYS as OLD_TOYS, _door, _window, fast
from more_trains import MORE
from trainart import Pen

def plain():
    """A train with no operator colours, for a train that has no drawing."""
    p = Pen(); p.rail(); T.star_under(p); p.coupler()
    p.path(T.STAR, "PALE", 12); p.clip(T.STAR)
    p.rect(40, 0, 2060, 68, "ROOF"); p.rect(168, 68, 2060, 73, "STEEL"); p.rect(248, 104, 2060, 194, "BAND")
    p.rect(40, 247, 2060, 350, "STEEL"); p.path("M40,68 L85,68 Q74,150 64,222 L40,222Z", "INK"); p.unclip()
    p.path(T.STAR, w=9)
    p.line(168, 12, 168, 288, 6); p.line(62, 273, 168, 273, 3.5); p.line(250, 271.5, 2046, 271.5, 6)
    p.circ(119, 222, 9.5, "WHITE", 3); T.cab_window(p)
    p.rect(170, 74, 249, 270, "PALE", 0, 4.5); p.glass(184, 94, 232, 198, 2, 6, split=146)
    for a, b in ((290, 442), (728, 782), (805, 957), (983, 1139), (1165, 1316), (1339, 1394), (1629, 1760), (1785, 1938)): p.glass(a, 112, b, 187)
    for x in (535, 1431): p.doors(x, f="SHINE", step=False); p.button(x+161)
    T.star_end(p, "PALE"); return "".join(p.o)

# ---- small toy trains, 108 x 44 ----------------------------------------------------
def toy_plain(p):
    d = f"M87,{Y0} H35 Q25.7,{Y0} 25.1,8.8 L22,26.8 L24.5,{Y1} H87Z"
    p.clip(d); p.rect(20, Y0, 107, Y1, "WHITE"); p.rect(20, 27, 107, Y1, "INK"); p.path("M20,7 H31 L28,21 H20Z", "INK")
    p.rect(33, WT, 41, WB, "INK", 1); _door(p, 46, "WHITE", 7); p.rect(46, 7, 48, 32, "INK"); p.rect(60, 7, 62, 32, "INK"); _window(p, 68, 82)
    p.unclip(); p.path(d, w=2)

def toy_345(p):
    d = f"M87,{Y0} H40 Q31,{Y0} 29,9 L22,25 V{Y1} H87Z"
    p.clip(d); p.rect(20, Y0, 107, Y1, "WHITE"); p.rect(38, WT-2, 107, WB+2, "INK"); p.rect(36, 25, 107, Y1, "BLUE")
    p.path("M20,0 H42 Q36,8 33,24 H20Z", "INK"); p.rect(20, 28, 36, Y1, "INK")
    _door(p, 46, "WHITE", 6); p.rect(68, WT, 82, WB, "WHITE", 1); p.unclip(); p.path(d, w=2)

def toy_1972(p):
    d = f"M87,9 H34 Q26,9 25,14 L22,24 V{Y1} H87Z"                              # a Tube train is low
    p.clip(d); p.rect(20, 8, 107, Y1, "WHITE"); p.rect(20, 28, 107, Y1, "BLUE"); p.path(f"M20,8 H42 V{Y1} H20Z", "RED")
    p.path("M20,13 H31 V23 H20Z", "INK"); p.rect(34, 14, 39, 23, "WHITE", 1)
    p.rect(47, 12, 61, 32, "RED", 0, 2); p.rect(50, 15, 53, 23, "WHITE"); p.rect(55, 15, 58, 23, "WHITE"); p.rect(67, 14, 82, 23, "INK", 1)
    p.unclip(); p.path(d, w=2)

def toy_dlr(p):
    d = f"M87,{Y0} H34 Q27,{Y0} 26,7 L22,22 V{Y1} H87Z"
    p.clip(d); p.rect(20, Y0, 107, Y1, "WHITE"); p.rect(38, 23, 107, Y1, "GREEN"); p.rect(38, 8, 107, 22, "INK")
    p.path(f"M20,0 H36 L31,{Y1} H20Z", "INK"); p.path("M20,8 H30 L27,20 H20Z", "WHITE")
    _door(p, 46, "WHITE", 6); p.rect(68, WT, 82, WB-1, "WHITE", 1); p.unclip(); p.path(d, w=2)

def toy_gwr(p):
    d = f"M97,{Y0} H56 Q44,{Y0} 35,10 L24,20 Q17,25 17,30 L20,{Y1} H97Z"
    fast(p, d, "M52,0 L42,7 L29,21 H16 V0Z", "GREEN", "GREEN", None, [("M10,26 H107 V28 H10Z", "WHITE")], "WHITE", side="WHITE")
    p.rect(77, WT, 93, WB, "WHITE", 1)

def toy_701(p):
    """Black screen with a yellow line, dark blue, then white."""
    d = f"M87,{Y0} H42.5 Q33.2,2.6 29.4,10.7 Q22.6,23.1 22,29.9 L23.9,{Y1} H87Z"
    p.clip(d); p.rect(20, Y0, 107, Y1, "WHITE"); p.path(f"M20,7 H66 V23 L58,{Y1} H20Z", "MIDNIGHT")
    p.path("M20,0 H40 Q34,8 29,28 H20Z", "INK"); p.path("M39,0 H43 Q36,9 32,28 H28 Q32,9 39,0Z", "YELLOW")
    _door(p, 46, "WHITE", 7); _window(p, 70, 83); p.unclip(); p.path(d, w=2)

TRAINS = {**T.TRAINS, **T.AWAY, **MORE,
          "plain-train": (plain, "Train", "WHITE", "INK", (1.50, 62), (1.38, 88), 0, 2112)}
END = (22, 87)
TOYS = {**OLD_TOYS, "plain-train": (toy_plain, *END), "elizabeth-class345": (toy_345, *END), "bakerloo-1972": (toy_1972, *END),
        "dlr-b23": (toy_dlr, *END), "gwr-class800": (toy_gwr, *FAST), "swr-class701": (toy_701, *END)}
STRIPS = ("clan-line", "british-pullman", "flying-scotsman", "tornado", "jacobite", "lakeside-42073", "ravenglass-river-irt")
