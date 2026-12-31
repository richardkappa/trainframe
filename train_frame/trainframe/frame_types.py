"""What a person can select when they add a frame: an e-ink frame, a computer screen, or a print on A4 paper.

The e-ink models are in the order of boards/boards.json of the esp32-photoframe firmware, in groups by size. A frame
sends the size and the colours of its panel, but not its model. Two models can send the same: a 7.09-inch and a
13.3-inch panel both have 1200 x 1600 pixels. So the size in inches comes from the selection.
"""
from __future__ import annotations

from dataclasses import dataclass

from .panels import COLOURS, PANELS, Panel

KINDS = ("eink", "screen", "a4")


@dataclass(frozen=True)
class Model:
    boards: tuple[str, ...]     # id in boards.json
    label: str
    inches: str
    panel: tuple[int, int, str]

    @property
    def tall(self) -> bool:
        """How it usually hangs: as the panel is made."""
        return self.panel[1] > self.panel[0]

    def on(self, tall: bool) -> Panel:
        w, h, colours = self.panel
        return PANELS[f"{w}x{h}-{colours}-{'portrait' if tall else 'landscape'}"]


BIG, SMALL = (1200, 1600, "spectra6"), (800, 480, "spectra6")
GRAY4, BW = (800, 480, "gc4"), (800, 480, "bw")
_BOARD = "seeedstudio_"
MODELS = {
    "ee02-13": Model((_BOARD + "xiao_ee02",), "Seeed XIAO EE02 (13.3-inch)", "13.3", BIG),
    "e1004": Model((_BOARD + "reterminal_e1004",), "Seeed reTerminal E1004", "13.3", BIG),
    "waveshare-13": Model(("waveshare_epaper_133e6",), "Waveshare ePaper-13.3E6", "13.3", BIG),
    "bloomin8": Model(("bloomin8_133_gen1", "bloomin8_133_gen2"), "Bloomin8 Canvas", "13.3", BIG),
    "ee02-7": Model((_BOARD + "xiao_ee02",), "Seeed XIAO EE02 (7.09-inch)", "7.09", BIG),
    "photopainter": Model(("waveshare_photopainter_73",), "Waveshare PhotoPainter", "7.3", SMALL),
    "e1002": Model((_BOARD + "reterminal_e1002",), "Seeed reTerminal E1002", "7.3", SMALL),
    "ee04-colour": Model((_BOARD + "xiao_ee04",), "Seeed XIAO EE04 (colour)", "7.3", SMALL),
    "openpaper7": Model(("paperlesspaper_openpaper7",), "paperlesspaper OpenPaper 7", "7.3", SMALL),
    "hat-colour": Model(("generic_esp32s3", _BOARD + "xiao_esp32c5"), "ESP32 with Waveshare HAT (colour)", "7.3", SMALL),
    "ee03": Model((_BOARD + "xiao_ee03",), "Seeed XIAO EE03", "10.3", (1872, 1404, "gc16")),
    "e1003": Model((_BOARD + "reterminal_e1003",), "Seeed reTerminal E1003", "10.3", (1872, 1404, "gc16")),
    "e1001": Model((_BOARD + "reterminal_e1001",), "Seeed reTerminal E1001", "7.5", GRAY4),
    "ee04-gray": Model((_BOARD + "xiao_ee04", _BOARD + "xiao_ee05"), "Seeed XIAO EE04 or EE05 (4 grays)", "7.5", GRAY4),
    "ee04-bw": Model((_BOARD + "xiao_ee04", _BOARD + "xiao_ee05"), "Seeed XIAO EE04 or EE05 (black and white)", "7.5", BW),
    "hat-gray": Model(("generic_esp32s3",), "ESP32 with Waveshare HAT (4 grays)", "7.5", GRAY4),
    "hat-bw": Model(("generic_esp32s3",), "ESP32 with Waveshare HAT (black and white)", "7.5", BW),
    "m5paper": Model(("m5stack_m5paper_v11",), "M5Stack M5Paper v1.1", "4.7", (960, 540, "gc16")),
    "ee05-4": Model((_BOARD + "xiao_ee05",), "Seeed XIAO EE05 (4.26-inch)", "4.26", BW),
    "sticky": Model((_BOARD + "reterminal_sticky",), "Seeed reTerminal Sticky", "3.97", GRAY4),
}
NOT_YET = {"picpak"}            # boards that need new drawing code (400 x 300, four colours)
SCREENS = {"1920x1080": (1920, 1080), "2560x1440": (2560, 1440)}        # in landscape


def choices() -> dict:
    """For the page: the models in groups, and how each usually hangs."""
    groups: dict[str, list] = {}
    for key, m in MODELS.items():
        groups.setdefault(f"{m.inches}-inch, {COLOURS[m.panel[2]]}", []).append([key, m.label, m.tall])
    return {"models": groups, "screens": list(SCREENS)}
