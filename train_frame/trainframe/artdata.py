"""Read the data files of the drawings: art/batches/<batch>/trains.json, facts.json, rules.json and whole.json.

Each batch of drawings has its own files, so that several people can add drawings at the same time.
The app and the scripts in art/ find all the batches automatically. How to write the files: art/README.md.
A bad file does not stop the app: that file is not used. The tests in tests/art are strict.
"""
from __future__ import annotations

import json
import os
import re
from functools import lru_cache
from pathlib import Path

ART_DIR = Path(os.environ.get("TRAINFRAME_ART") or Path(__file__).resolve().parents[1] / "art")
PLAIN = "plain"         # key of the drawing with no operator colours, for a train that has no drawing


def batches() -> list[str]:
    """Names of the batches in the order of their numbers: 0-first, 1-..., 10-..."""
    root = ART_DIR / "batches"
    names = [p.name for p in root.iterdir() if p.is_dir() and re.match(r"\d+-", p.name)] if root.is_dir() else []
    return sorted(names, key=lambda n: (int(n.split("-")[0]), n))


def read(batch: str, kind: str) -> dict:
    """One data file. An absent file is empty."""
    try:
        data = json.loads((ART_DIR / "batches" / batch / f"{kind}.json").read_text(encoding="utf-8"))
        if isinstance(data, dict):
            return data
        raise ValueError
    except FileNotFoundError:
        return {}
    except (OSError, ValueError) as e:
        print(f"art/batches/{batch}/{kind}.json is not usable: {type(e).__name__}", flush=True)
        return {}


@lru_cache(maxsize=1)
def trains() -> dict[str, dict]:
    """{folder in art/: its line in trains.json, and "batch"}. The first batch with a folder owns it."""
    found: dict[str, dict] = {}
    for b in batches():
        for folder, line in read(b, "trains").items():
            if isinstance(line, dict):
                found.setdefault(folder, {**line, "batch": b})
    return found


@lru_cache(maxsize=1)
def whole() -> dict[str, dict]:
    """{folder: how to make the complete train from its drawing}. See art/README.md."""
    found: dict[str, dict] = {}
    for b in batches():
        for folder, line in read(b, "whole").items():
            found.setdefault(folder, line)
    return found


@lru_cache(maxsize=1)
def facts() -> dict[str, dict]:
    """{subject: {"name", "facts"}}. A subject is a class ("377"), a class of one operator ("377-SE") or a folder."""
    found: dict[str, dict] = {}
    for b in batches():
        for subject, entry in read(b, "facts").items():
            found.setdefault(subject, entry)
    return found


@lru_cache(maxsize=1)
def rules() -> dict:
    """All the rules.json files as one: {"groups", "similar", "usual", "rules"}.

    For "similar" and "usual", the batch with the highest number wins. The class rules are in the order
    in which the app tries them: most conditions first, then the highest batch, then the order in the file.
    """
    out: dict = {"groups": {}, "similar": {}, "usual": {}}
    lines = []
    for n, b in enumerate(batches()):
        data = read(b, "rules")
        for part in out:
            out[part].update(data.get(part) or {})
        lines += [(-sum(k in r for k in ("at", "to", "coaches")), -n, i, r) for i, r in enumerate(data.get("rules") or [])]
    out["rules"] = [r for *_, r in sorted(lines, key=lambda x: x[:3])]
    return out


def subject(folder: str) -> str:
    """The entry in facts.json for a drawing: its first class, or its folder name if it has no class."""
    return next(iter(trains().get(folder, {}).get("classes") or []), folder)


def drawn(operator: str, train_class: str) -> bool:
    return any(operator in t.get("operators", ()) and train_class in t.get("classes", ()) for t in trains().values())
