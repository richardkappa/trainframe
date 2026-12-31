"""Focus times: for some hours, a station shows only the trains to the places that the user selected.

One rule: {"days": "weekdays", "from": "07:15", "to": "08:30", "stations": {"KGX": ["Leeds", "York"]}}
A station that no rule names is not changed. If no train of a station agrees, the station shows all its trains.
"""
from __future__ import annotations

from datetime import datetime

MINUTES = 90        # in a focus time the list shows all the trains of the next 90 minutes
PER_PLACE = 12      # and at most this many to each place


def place(name: str) -> str:
    """One form of a place name: "Blackfriars" and "London Blackfriars" are the same place."""
    return name.casefold().strip().removeprefix("london ")


def active(settings, now: datetime) -> dict[str, set[str]]:
    """Station code -> the places (as `place` gives them) that it shows at `now` (London time)."""
    return {crs: {place(p) for p in names} for crs, names in selected(settings, now).items()}


def selected(settings, now: datetime) -> dict[str, list[str]]:
    """The same, with the names as the user selected them."""
    result: dict[str, list[str]] = {}
    clock, weekend = f"{now:%H:%M}", now.weekday() >= 5
    for rule in getattr(settings, "focus_times", None) or []:
        try:
            start, end = rule["from"], rule["to"]
            if start < end:
                on, day = start <= clock < end, weekend
            else:                   # past midnight: the part after midnight is of the day before
                on = clock >= start or clock < end
                day = (now.weekday() - 1) % 7 >= 5 if clock < end else weekend
            if not on or rule["days"] == ("weekdays" if day else "weekends"):
                continue
            for crs, places in rule["stations"].items():
                if places:
                    got = result.setdefault(crs, [])
                    got += [p for p in places if place(p) not in {place(x) for x in got}]
        except (KeyError, TypeError, AttributeError):
            continue
    return result


def narrow(rows: list, settings, now: datetime) -> tuple[list, set[str]]:
    """The departure rows of a board, without those that a focus time hides. Also: the stations that it changed."""
    wanted = active(settings, now)
    changed = {crs for crs, places in wanted.items()
               if any(r.departure.station_crs == crs and place(r.departure.destination) in places for r in rows)}
    return [r for r in rows if r.departure.station_crs not in changed
            or place(r.departure.destination) in wanted[r.departure.station_crs]], changed
