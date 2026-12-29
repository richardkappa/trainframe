"""Batch 15: two more engines that pull special trains in 2027, and that had no drawing.

Drawn from the sizes in the sources and from looking at photos (see notes.md). The parts are from batch 9.
"""
import importlib.util, os

import more_trains as M
import trains as T
from more_trains import _curve, _frame, chimney, coach, old_coach, rod, wheel
from trainart import Pen

def _parts(batch):
    """The drawing functions of a different batch."""
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), batch, "drawings.py")
    spec = importlib.util.spec_from_file_location("parts_"+batch.replace("-", "_"), path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
H = _parts("9-heritage")


def sir_berkeley():
    """A very small engine: the water tank sits on the boiler like a saddle, and the driver has no cab."""
    p = Pen(); p.rail(-30, 5200); f, ln = "GREEN", "YELLOW"; W, r = (172, 332, 492), 47
    p.path("M36,270 H672 V304 H36Z", "INK", 6)
    H.drivers(p, W, r, f, 10, bal=False)
    y = 384-r+12; p.line(W[0], y, W[2], y, 17); p.line(W[0], y, W[2], y, 9, "RED")                        # the rods are red
    for x in W: p.circ(x, y, 11, "SHINE", 5)
    H.smokebox(p, 118, 218, 134, 258); p.path("M210,150 H440 V256 H210Z", f, 8)                           # boiler
    for x in (300, 392): p.line(x, 214, x, 252, 5, ln)
    chimney(p, 166, 58, 20, 134)
    p.path("M204,208 V122 Q206,96 234,94 H404 Q430,96 432,122 V208 Q318,220 204,208Z", f, 9)              # saddle tank
    _curve(p, "M220,194 V126 Q222,110 238,109 H398 Q414,110 416,126 V194Z", ln, 4)
    H.plate(p, 238, 134, 398, 172, "SIR BERKELEY", "BAND", "YELLOW", 19)
    p.rect(294, 78, 342, 94, "BAND", 4, 6)                                                               # filler of the tank
    p.path("M444,150 L452,92 Q454,66 462,60 H474 Q482,66 484,92 L492,150Z", "YELLOW", 6)                 # brass cover of the safety valves
    p.path("M436,150 H520 V262 H436Z", f, 8)                                                             # firebox
    p.rect(504, 44, 518, 262, f, 4, 6)                                                                   # weatherboard, from the side
    for a in (66, 98): p.rect(495, a, 527, a+22, "YELLOW", 5, 5)                                          # frame of its round window
    p.path("M518,262 V168 H566 V226 H606 V150 H672 V262Z", f, 9)                                         # low sides, with a step for the driver
    _frame(p, 616, 166, 660, 246, ln, 4, 8); _frame(p, 528, 182, 556, 246, ln, 4, 6); H.coal(p, 612, 666, 148, 20)
    p.line(588, 226, 588, 120, 7); p.circ(588, 116, 9, "RED", 4)                                         # brake handle
    p.rect(52, 214, 106, 260, f, 4, 7); _frame(p, 62, 224, 96, 250, ln, 4, 4)                             # sand box
    p.rect(30, 256, 684, 274, "RED", 3, 6); H.steps(p, 572, 274, 34)
    H.buffer(p, 286); H.rear(p, 676, 286)
    if T.FOLLOW: old_coach(p, 766, "RED")
    return "".join(p.o)


def britannia():
    """A big express engine: a high plate with air below it, and black smoke plates with the name."""
    p = Pen(); p.rail(-30, 5200); f, ln = "GREEN", "ORANGE"; lead, drv, trail, r = (138, 326), (512, 725, 939), 1208, 94
    p.path("M36,252 H1360 V286 H1290 L1240,306 H1050 L1010,318 H84 L36,304Z", "INK", 6)
    p.path("M420,6 L800,-6 H1150 V232 H1000 L960,190 H420Z", f, 9); H.smokebox(p, 190, 426, 2, 190)
    for x in (432, 590, 750, 930): p.line(x, 10 if x < 500 else 2, x, 150, 5, ln)
    chimney(p, 300, 96, -28, 2); p.path("M640,0 Q642,-22 668,-22 H716 Q742,-22 744,-2Z", f, 7); H.valves(p, 1040, -6)
    p.line(440, 52, 1140, 44, 5, "SHINE")
    for x in lead: wheel(p, x, 46, "BAND", 10)
    wheel(p, trail, 50, "BAND", 10); H.drivers(p, drv, r, "BAND", 15)
    p.path(f"M{trail-58},296 H{trail+58} L{trail+18},312 L{trail+12},344 H{trail-12} L{trail-18},312Z", "STEEL", 6); p.circ(trail, 332, 9, "SHINE", 4)
    p.path("M34,240 H96 L176,160 H1150 V178 H186 L108,256 H34Z", "BAND", 6); p.line(190, 169, 1144, 169, 3, ln)   # the high plate
    M.motion(p, (196, 320), drv, r, "BAND", ln)
    p.path("M146,162 V44 Q148,14 184,12 H372 V162Z", "BAND", 8)                                           # smoke plate
    H.plate(p, 176, 74, 348, 108, "BRITANNIA", "RED", "YELLOW", 25)
    H.buffer(p); H.lamp(p, 212)
    H.cab(p, 1140, 1356, -14, 242, f, ln, "70000", "YELLOW", 54, wins="square"); H.steps(p, 1312)
    H.tender(p, 1408, 2050, f, ln, "BAND", None, r=50, top=36)
    p.circ(1729, 158, 28, "YELLOW", 5); p.circ(1729, 158, 15, "RED", 3)                                   # a plain badge, not the real crest
    if T.FOLLOW: coach(p, 2120, "RED", "IVORY")
    return "".join(p.o)


# folder: (function, title, background ink, title ink, portrait (scale, x), landscape (scale, x), cut-out x0, x1)
P = (1.32, 84)
TRAINS = {
    "middleton-sir-berkeley": (sir_berkeley, "Sir Berkeley", "PASTEL", "INK", P, (1.10, 90), -14, 730),
    "britannia":              (britannia,    "Britannia",    "CREAM",  "INK", P, (0.80, 70), -14, 2090),
}
TOYS = {}                       # these trains are never in the departure list
STRIPS = tuple(TRAINS)
