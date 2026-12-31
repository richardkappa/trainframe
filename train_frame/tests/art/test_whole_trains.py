"""The complete trains, as in the boxes: no gap between two vehicles, wheels below each vehicle, and the correct numbers."""
import io
import json
import sys
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "art")]

from trainframe.render import art, raster  # noqa: E402

# Empty places near the floor that are correct: the number of them, and the reason.
GAPS = {
    "ballast-cleaner": 3,       # the chain and the open frame of the machine
    "ffestiniog-fairlie": 2,    # its coaches have no coupling in the drawing
    "fire-train": 1,            # the water in front of the train
    "mail-rail": 1,             # two trains
    "pump-trolley": 2,          # three pairs of trolleys
    "rail-crane": 1,            # the hook
    "snowdon-wyddfa": 1,        # the engine pushes its coach, and there is no coupling
    "stoneblower": 2, "tamper": 7, "track-layer": 1,        # open frames with tools
    "wuppertal-monorail": 1,    # it hangs from its rail
}
NO_WHEELS = {"shanghai-maglev", "disney-monorail", "wuppertal-monorail", "lynton-cliff-railway"}     # nothing goes on two rails below the train

# Sources: notes.md of each batch. (cars, wheels on one side, y just above the roofs, pantographs)
COUNTS = {
    "class395-southeastern": (2, 12, -24, 1),       # only the end cars have a pantograph
    "tgv-sud-est": (1, 10, -36, 1),                 # engine 4, then 2 + 2 + 2: two carriages share the wheels in the middle
    "class373-eurostar": (1, 10, -28, 1),
    "tram-cr4000": (1, 6, -16, 1),
    "tram-variobahn": (1, 6, -16, 1),
    "class231-tfw": (0, 8, -40, 0),                 # the engine car stands on the wheels of the cars next to it
}


def runs(folder, cars, y, height, x=0, width=None):
    """The parts of the train between y and y + height that are not empty: [(left, right), ...], in centimetres."""
    width = width or art.whole(folder).length(cars)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width // 2}" height="{max(2, height // 2)}" '
           f'viewBox="{x} {y} {width} {height}" preserveAspectRatio="none">{art.side_view(folder, cars, False)}</svg>')
    with Image.open(io.BytesIO(raster.svg_to_png(svg, width // 2, max(2, height // 2)))) as im:
        full = np.asarray(im.convert("RGBA"))[..., 3].max(0) > 40
    edge = np.flatnonzero(np.diff(np.r_[0, full, 0]))
    found = []
    for a, b in zip(edge[::2] * 2, edge[1::2] * 2):
        if found and a - found[-1][1] <= 4:         # a line of one or two pixels is only a soft edge
            found[-1] = (found[-1][0], int(b))
        else:
            found.append((int(a), int(b)))
    return found


@pytest.mark.parametrize("folder", art.all_trains())
def test_vehicles_are_coupled(folder):
    """Look near the floor (y = 220 to 330): the roofs can touch when the coupling is not there."""
    t = art.whole(folder)
    found = runs(folder, min(3, t.most), 220, 110)
    assert len(found) - 1 == GAPS.get(folder, 0), [(a[1], b[0]) for a, b in zip(found, found[1:])]


@pytest.mark.parametrize("folder", sorted(set(art.all_trains()) - NO_WHEELS))
def test_each_vehicle_has_wheels(folder):
    t = art.whole(folder)
    n = min(2, t.most)
    front, car = t.length(0) // (1 + t.back), t.length(1) - t.length(0)
    assert runs(folder, n, 372, 8, 0, front), "the front has no wheels"
    for i in range(n):
        assert runs(folder, n, 372, 8, front + i * car, car), f"car {i + 1} has no wheels"


@pytest.mark.parametrize("folder", COUNTS)
def test_number_of_wheels_and_pantographs(folder):
    cars, wheels, roof, arms = COUNTS[folder]
    assert len(runs(folder, cars, 376, 4)) == wheels
    assert len(runs(folder, cars, roof, 4)) == arms


def test_the_variobahn_has_five_parts():
    """Its facts say so. The four rubber folds are lower than the roofs."""
    assert len(runs("tram-variobahn", 1, 36, 6)) == 5


def test_all_whales_are_25_metres_long():
    """art/README.md. A long Eurostar train is 394 metres."""
    rows = json.loads((ROOT / "trainframe/data/general_facts.json").read_text(encoding="utf-8"))
    texts = [r["text"] for r in rows if "blue whales" in r["text"]]
    assert texts == ["A long Eurostar train is as long as about 16 blue whales in a line."] and round(394 / 25) == 16
    for path in sorted((ROOT / "art/batches").glob("*/facts.json")):
        for entry in json.loads(path.read_text(encoding="utf-8")).values():
            for f in entry.get("fun", []):
                if "blue whale" in f["text"] and " as long as " in f["text"]:
                    assert "25 metres" in f["sum"] or "/ 25 =" in f["sum"], f
