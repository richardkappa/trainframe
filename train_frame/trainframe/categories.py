"""The type of each drawn train, so that the user can select which trains the random box shows."""
from __future__ import annotations

from . import artdata

# name -> words on the settings page
CATEGORIES = {"local": "Local and commuter", "highspeed": "High speed and long distance", "international": "International",
              "underground": "London Underground", "trams": "Trams and DLR", "sleeper": "Sleeper trains",
              "steam": "Special Trains", "freight": "Freight", "work": "Work trains", "bus": "Buses"}

_HIGHSPEED = {"91", "180", "220", "221", "222", "390", "395", "800", "801", "802", "803", "805", "807", "810"}
_UNDERGROUND = {"BAKERLOO", "CENTRAL", "CIRCLE", "DISTRICT", "HAMMERSMITH-CITY", "JUBILEE", "METROPOLITAN", "NORTHERN",
                "PICCADILLY", "VICTORIA", "WATERLOO-CITY"}


# the train of each type that the preview offers: the first folder that starts like this, else the first of the type
EXAMPLES = {"local": "class378", "highspeed": "lner-class801", "steam": "flying-scotsman", "international": "class374", "underground": "victoria",
            "trams": "cr4000", "freight": "freight-class66", "work": "leaf-train"}


def examples(folders) -> list[tuple[str, str]]:
    """(drawing folder, words) with one drawing for each type."""
    found: dict[str, str] = {}
    for folder in folders:
        kind = category(folder)
        start = EXAMPLES.get(kind)
        if kind not in found or start and folder.startswith(start) and not found[kind].startswith(start):
            found[kind] = folder
    return [(found[kind], words) for kind, words in CATEGORIES.items() if kind in found]


def category(folder: str) -> str:
    """One type for each drawing. A new batch can set "category" in trains.json."""
    line = artdata.trains().get(folder, {})
    if line.get("category") in CATEGORIES:
        return line["category"]
    classes, operators = set(line.get("classes", [])), set(line.get("operators", []))
    batch = line.get("batch", "")
    if folder.startswith("freight-"):
        return "freight"
    if batch.startswith("10-"):
        return "work"
    if batch.startswith("9-") or line.get("group") == "Special Trains":
        return "steam"
    if "BUS" in classes:
        return "bus"
    if "ES" in operators:
        return "international"
    if operators & {"DLR", "TRAM"}:
        return "trams"
    if operators & _UNDERGROUND:
        return "underground"
    if "sleeper" in folder or "night-riviera" in folder:
        return "sleeper"
    if classes & _HIGHSPEED:
        return "highspeed"
    return "local"
