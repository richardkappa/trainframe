"""Train class ESTIMATE from operator, station, destination and coach count.

No free feed gives the class. The rules are data: art/batches/<batch>/rules.json (how to write them: art/README.md).
Sources and limits: docs/DATA.md and the "source" of each rule.
"""
from __future__ import annotations

import hashlib

from .. import artdata


def group(name: str) -> frozenset[str]:
    """Station codes of a group in rules.json."""
    return frozenset(artdata.rules()["groups"].get(name, ()))


WINDRUSH = group("windrush")                # Class 378 only
CHATHAM_METRO = group("chatham-metro")      # the Southeastern Metro line London Victoria - Orpington


def _agrees(rule: dict, code: str, crs: str, coaches: int | None, destination: str) -> bool:
    if rule["operator"] != code:
        return False
    if "at" in rule and not any(crs == x or crs in group(x) for x in rule["at"]):
        return False
    if "to" in rule and not {x.strip().lower() for x in destination.split(" & ")} & {x.lower() for x in rule["to"]}:
        return False
    return "coaches" not in rule or coaches in rule["coaches"]


def find(operator_code: str, station_crs: str, coaches: int | None = None, destination: str = "",
         train: str = "") -> tuple[str | None, str | None]:
    """(class, None) if a rule gives the class; (None, possible class) if it can be one of some classes.

    The possible class is only for the picture: do not show its name or its facts. `train` is a text that
    stays the same for one train, for example its time: the same train always gets the same picture.
    """
    code, crs = (operator_code or "").upper(), (station_crs or "").upper()
    for rule in artdata.rules()["rules"]:
        if not _agrees(rule, code, crs, coaches, destination or ""):
            continue
        if "class" in rule:
            return rule["class"], None
        choices = [c for c in rule["one_of"] if artdata.drawn(code, c)] or rule["one_of"]
        n = int(hashlib.sha256(f"{code}|{crs}|{destination}|{train}".encode()).hexdigest()[:8], 16)
        return None, choices[n % len(choices)]
    return None, None


def likely(operator_code: str, station_crs: str, coaches: int | None = None, destination: str = "") -> list[str]:
    """The classes that such a train can be, from the first rule that agrees. Empty if no rule agrees."""
    code, crs = (operator_code or "").upper(), (station_crs or "").upper()
    for rule in artdata.rules()["rules"]:
        if _agrees(rule, code, crs, coaches, destination or ""):
            return sorted({rule["class"]} if "class" in rule else set(rule["one_of"]))
    return []


def estimate_class(operator_code: str, station_crs: str, coaches: int | None, destination: str = "") -> str | None:
    """The class, or None if it is not certain enough."""
    return find(operator_code, station_crs, coaches, destination)[0]
