"""National Rail Live Departure Board (LDBWS REST, Rail Data Marketplace)."""
from __future__ import annotations

import os
from dataclasses import dataclass
from datetime import datetime, timedelta

from ..model import Departure
from . import classes, http
from .http import DataError
from .timeutil import clock_near

# The marketplace puts the product version in the path, so it can change.
# TRAINFRAME_LDBWS_URL replaces this list.
BASES = [
    "https://api1.raildata.org.uk/1010-live-departure-board-dep1_2/LDBWS/api/20220120",
    "https://api1.raildata.org.uk/1010-live-departure-board-dep/LDBWS/api/20220120",
]
_good_base: str | None = None


@dataclass
class BoardRow:
    departure: Departure
    destination_crs: str


def _coaches(service: dict) -> int | None:
    length = service.get("length")
    if isinstance(length, int) and length > 0:   # the feed sends 0 for "not known"
        return length
    coaches = (service.get("formation") or {}).get("coaches") or []
    return len(coaches) or None


def parse_board(payload, station_crs: str, now: datetime) -> list[BoardRow]:
    """Read a StationBoard or StationBoardWithDetails. `now` must be London time."""
    if payload is None:
        return []
    if not isinstance(payload, dict) or not ({"trainServices", "generatedAt", "crs"} & payload.keys()):
        raise DataError("Departures: the answer was not understood")
    rows = []
    services = [(s, False) for s in payload.get("trainServices") or []]
    services += [(s, True) for s in payload.get("busServices") or []]          # usually rail replacement buses
    for service, bus in services:
        try:
            scheduled = clock_near(service.get("std"), now)
            ends = service.get("destination") or service.get("currentDestinations") or []
            kind = service.get("serviceType", "train")
            if scheduled is None or not ends or kind not in ("train", "bus"):
                continue  # no std: the train ends here
            bus = bus or kind == "bus"
            etd = str(service.get("etd") or "").strip()
            cancelled = bool(service.get("isCancelled")) or etd.lower() == "cancelled"
            if cancelled:
                expected = None
            elif etd.lower() == "on time":
                expected = scheduled
            else:  # "HH:MM", or "Delayed" which has no time
                expected = clock_near(etd, scheduled)
            code = str(service.get("operatorCode") or "").upper()
            coaches = _coaches(service)
            destination = " & ".join(str(e["locationName"]) for e in ends)
            sure, possible = ("BUS", None) if bus else classes.find(code, station_crs, coaches, destination, f"{scheduled:%H:%M}")
            rows.append(BoardRow(Departure(
                station_crs=station_crs,
                destination=destination,
                scheduled=scheduled, expected=expected, cancelled=cancelled,
                operator_code=code, operator=str(service.get("operator") or ""),
                coaches=coaches, train_class=sure, possible_class=possible,
            ), str(ends[0].get("crs") or "")))
        except (AttributeError, KeyError, TypeError):
            continue  # one bad row must not lose the board
    return rows


def fetch_board(key: str, station_crs: str, now: datetime, window: int) -> list[BoardRow]:
    global _good_base
    override = os.environ.get("TRAINFRAME_LDBWS_URL")
    if override:
        bases = [override.rstrip("/")]
    else:
        bases = sorted(BASES, key=lambda b: b != _good_base)
    window = max(1, min(int(window), 120))
    headers = {"x-apikey": key.strip()}
    first_error: DataError | None = None
    for base in bases:
        # The simple board has all we need. The detailed board is limited to about 10 rows.
        for operation, count in (("GetDepartureBoard", 50), ("GetDepBoardWithDetails", 9)):
            try:
                payload = http.get_json("Departures", f"{base}/{operation}/{station_crs}",
                                        {"numRows": count, "timeWindow": window}, headers)
                rows = parse_board(payload, station_crs, now)
                _good_base = base
                return rows
            except DataError as exc:
                first_error = first_error or exc
                if exc.status in (401, 403):
                    break      # wrong key for this address: try the next address
                if exc.status not in (404, 500):
                    raise      # no connection or too many requests: do not repeat
    raise first_error


def in_window(d: Departure, now: datetime, minutes: int) -> bool:
    end = now + timedelta(minutes=minutes)
    if d.expected is None and not d.cancelled:   # "Delayed": still on the board, time unknown
        return d.scheduled <= end
    return now <= (d.expected or d.scheduled) <= end
