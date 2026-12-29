"""Special trains from the Realtime Trains API (https://data.rtt.io)."""
from __future__ import annotations

import hashlib
import threading
import time
from dataclasses import dataclass
from datetime import datetime, timedelta

from ..model import SpecialTrain, Station
from . import http
from .http import DataError
from .timeutil import parse_iso

BASE = "https://data.rtt.io"
SOURCE = "Realtime Trains"
MAX_LOCAL = 4
MAX_REQUESTS = 9    # 1 token + the stations + a maximum of 2 routes; the free limit is 10 a minute
CACHE_SECONDS = 3 * 3600
FAIL_SECONDS = 15 * 60

# Operators that run normal timetable trains. Any other passenger train is "special".
# From github.com/realtimetrains/nr-reference-data operators.csv (CC-BY 4.0).
REGULAR = frozenset("""AW CC CH CS EM ES FC GC GN GR GW GX HC HT HX IL LD LE LF LM LO LT ME NT
SE SJ SN SR SW TL TP TW VT XC XR""".split())

_lock = threading.Lock()
_tokens: dict[str, tuple[str, float, frozenset]] = {}
_results: dict[tuple, tuple[float, object]] = {}
_reports: dict[tuple, dict] = {}     # what the last good search read, for the test on the settings page


@dataclass
class Found:
    special: SpecialTrain
    identity: str


# --- access ------------------------------------------------------------------

def parse_access_token(payload) -> tuple[str, float, frozenset]:
    try:
        token = payload["token"]
        until = parse_iso(payload["validUntil"])
        if not isinstance(token, str) or not token or until is None:
            raise ValueError
        return token, until.timestamp(), frozenset(payload.get("entitlements") or [])
    except (AttributeError, KeyError, TypeError, ValueError):
        raise DataError("Special trains: the token answer was not understood") from None


def access(token: str) -> tuple[str, frozenset]:
    """Exchange a refresh token. A long-life access token is used as it is."""
    token = token.strip()
    name = hashlib.sha256(token.encode()).hexdigest()
    saved = _tokens.get(name)
    if saved and saved[1] - 60 > time.time():
        return saved[0], saved[2]
    try:
        result = parse_access_token(http.get_json(
            "Special trains", BASE + "/api/get_access_token",
            headers={"Authorization": "Bearer " + token}))
    except DataError as exc:
        if exc.status not in (400, 401, 403, 404):
            raise
        result = (token, time.time() + 3600, frozenset())
    _tokens[name] = result
    return result[0], result[2]


def _get(path: str, params: dict, bearer: str):
    return http.get_json("Special trains", BASE + path, params,
                         {"Authorization": "Bearer " + bearer})


# --- parsing -----------------------------------------------------------------

def _best_time(temporal: dict) -> datetime | None:
    """Time at this place; None if cancelled or diverted."""
    if temporal.get("displayAs") in ("CANCELLED", "DIVERTED"):
        return None
    for part in ("departure", "pass", "arrival"):
        data = temporal.get(part) or {}
        if data.get("isCancelled"):
            continue
        for field in ("realtimeActual", "realtimeForecast", "realtimeEstimate",
                      "scheduleAdvertised", "scheduleInternal"):
            when = parse_iso(data.get(field))
            if when:
                return when
    return None


def _place(pairs) -> str:
    return " & ".join((p.get("location") or {}).get("description") or "" for p in pairs or []).strip()


def parse_location(payload, place: str, near: bool | None) -> list[Found]:
    """Special passenger trains in a /gb-nr/location answer."""
    if payload is None:   # 204: no trains
        return []
    if not isinstance(payload, dict):
        raise DataError("Special trains: the answer was not understood")
    found = []
    for service in payload.get("services") or []:
        try:
            meta = service["scheduleMetadata"]
            operator = meta.get("operator") or {}
            if (operator.get("code") or "").upper() in REGULAR:
                continue
            if meta.get("modeType", "TRAIN") != "TRAIN" or meta.get("inPassengerService") is not True:
                continue  # freight, empty stock and engines on their own
            when = _best_time(service.get("temporalData") or {})
            if when is None:
                continue
            brand = (service.get("locationMetadata") or {}).get("stockBranding") or ""
            name = operator.get("name") or ""
            start, end = _place(service.get("origin")), _place(service.get("destination"))
            pullman = "pullman" in f"{brand} {name}".lower()
            title = brand or ("Pullman train" if pullman else "Special train")
            if start and end:
                title += f": {start} to {end}"
            found.append(Found(SpecialTrain(title, when, place, "pullman" if pullman else "other",
                                            near, SOURCE), meta.get("uniqueIdentity") or ""))
        except (AttributeError, KeyError, TypeError):
            continue
    return found


def parse_route(payload, local: dict[str, str], detailed: bool) -> tuple[bool | None, str, datetime | None]:
    """Does the train use a local station? -> (near, place, time there).

    Without detailed mode, places that the train only passes may be missing,
    so "not found" means "not known" (None) and not False.
    """
    try:
        for stop in payload["service"]["locations"]:
            for code in (stop.get("location") or {}).get("shortCodes") or []:
                when = _best_time(stop.get("temporalData") or {}) if code in local else None
                if when:
                    return True, local[code], when
    except (AttributeError, KeyError, TypeError):
        return None, "", None
    return (False if detailed else None), "", None


# --- search ------------------------------------------------------------------

def _search(token: str, stations: list[Station], watch: list[Station], now: datetime) -> tuple[list[SpecialTrain], dict]:
    bearer, entitlements = access(token)
    detailed = "allowDetailed" in entitlements
    extra = {"detailed": "true"} if detailed else {}
    local = {s.crs: s.name for s in stations[:MAX_LOCAL]}
    extra_places = {s.crs: s.name for s in watch if s.crs not in local}
    window = {"timeFrom": now.isoformat(timespec="seconds"),
              "timeTo": (now + timedelta(hours=23, minutes=58)).isoformat(timespec="seconds")}
    found: list[Found] = []
    error: DataError | None = None
    answered = False
    read = 0        # all the services in the answers, normal trains too
    for code, name, near in ([(c, n, True) for c, n in local.items()]
                             + [(c, n, None) for c, n in extra_places.items()]):
        try:
            try:
                payload = _get("/gb-nr/location", {"code": code, **window, **extra}, bearer)
            except DataError as exc:
                if exc.status != 400 or "timeTo" not in window:
                    raise
                window.pop("timeTo")  # the token may not allow a long time window
                payload = _get("/gb-nr/location", {"code": code, **window, **extra}, bearer)
            here = parse_location(payload, name, near)
            for item in here:
                item.special.watched = near is None
            found += here
            if isinstance(payload, dict):
                read += len(payload.get("services") or [])
            answered = True
        except DataError as exc:
            error = exc
            if exc.status != 404 and exc.status != 400:
                break  # refused, too many requests or no connection
    if error and not answered:
        raise error
    seen_local = {f.identity for f in found if f.special.near}
    result, taken = [], set()      # one train one time, also if it uses two watched stations
    for f in found:
        if f.special.near or f.identity not in seen_local | taken:
            result.append(f.special)
            if f.identity and not f.special.near:
                taken.add(f.identity)
    # Check the route of the first two that start further away.
    away = sorted((f for f in found if f.special in result and f.special.near is None and f.identity
                   and f.identity not in seen_local), key=lambda f: f.special.when)
    routes = max(0, min(2, MAX_REQUESTS - 1 - len(local) - len(extra_places)))
    for item in away[:routes]:
        try:
            identity = item.identity.removeprefix("gb-nr:")
            near, place, when = parse_route(
                _get("/gb-nr/service", {"uniqueIdentity": identity, **extra}, bearer), local, detailed)
        except DataError:
            break
        item.special.near = near
        if near:
            item.special.place, item.special.when = place, when
    return result, {"trains": read, "special": len(result)}


def _key(token: str, stations: list[Station], watch: list[Station]) -> tuple:
    return (hashlib.sha256(token.strip().encode()).hexdigest(), tuple(s.crs for s in stations[:MAX_LOCAL]),
            tuple(s.crs for s in watch))


def report(token: str, stations: list[Station], watch: list[Station] = []) -> dict | None:
    """{trains, special} of the last good search for this token and these stations."""
    return _reports.get(_key(token, stations, watch))


def find_specials(token: str, stations: list[Station], now: datetime, watch: list[Station] = []) -> list[SpecialTrain]:
    """Specials in the next 24 hours. Asks the service at most once each 3 hours."""
    key = _key(token, stations, watch)
    with _lock:
        saved = _results.get(key)
        if saved and saved[0] > time.time():
            if isinstance(saved[1], DataError):
                raise saved[1]
            return list(saved[1])
        try:
            value: object
            value, _reports[key] = _search(token, stations, watch, now)
            _results[key] = (time.time() + CACHE_SECONDS, value)
        except DataError as exc:
            _results[key] = (time.time() + FAIL_SECONDS, exc)
            _reports.pop(key, None)
            raise
        return list(value)
