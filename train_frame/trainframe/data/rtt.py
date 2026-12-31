"""Special trains and departure boards from the Realtime Trains API (https://data.rtt.io)."""
from __future__ import annotations

import hashlib
import threading
import time
from collections import deque
from dataclasses import dataclass, replace
from datetime import datetime, timedelta

from ..model import Departure, SpecialTrain, Station
from . import classes, http
from .http import DataError
from .ldbws import BoardRow
from .timeutil import parse_iso, to_london

BASE = "https://data.rtt.io"
SOURCE = "Realtime Trains"
MAX_LOCAL = 4
MAX_REQUESTS = 9    # 1 token + the stations + a maximum of 2 routes; the free limit is 10 a minute
CACHE_SECONDS = 3 * 3600
FAIL_SECONDS = 15 * 60
PART_SECONDS = 2 * 60       # a search that the request limit cut short
BOARD_SECONDS = 3 * 60
BOARD_FAIL_SECONDS = 60
NO_DEPARTURE = ("OPERATIONAL_ONLY", "ADVERTISED_SET_DOWN")      # passengers cannot get on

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


_sent: deque[float] = deque()           # times of the requests of the last minute
_sent_lock = threading.Lock()
_boards: dict[tuple, tuple[float, object]] = {}


def _request(name: str, url: str, params: dict | None, bearer: str):
    """One request. All requests pass here, so that the app stays below the limit of each minute."""
    with _sent_lock:
        now = time.monotonic()
        while _sent and now - _sent[0] >= 60:
            _sent.popleft()
        if len(_sent) >= MAX_REQUESTS:
            raise DataError(f"{name}: too many requests in one minute; try again soon", 429)
        _sent.append(now)
    return http.get_json(name, url, params, {"Authorization": "Bearer " + bearer})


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
        result = parse_access_token(_request("Realtime Trains", BASE + "/api/get_access_token", None, token))
    except DataError as exc:
        if exc.status not in (400, 401, 403, 404):
            raise
        result = (token, time.time() + 3600, frozenset())
    _tokens[name] = result
    return result[0], result[2]


def _get(path: str, params: dict, bearer: str):
    return _request("Special trains", BASE + path, params, bearer)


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


# --- departure board -----------------------------------------------------------

def _clock(text) -> datetime | None:
    value = parse_iso(text)
    return to_london(value) if value else None


def parse_departures(payload, station_crs: str) -> list[BoardRow]:
    """Departure rows from a /gb-nr/location answer."""
    if payload is None:
        return []
    if not isinstance(payload, dict) or not ({"services", "query", "systemStatus"} & payload.keys()):
        raise DataError("Departures: the answer of Realtime Trains was not understood")
    rows = []
    for service in payload.get("services") or []:
        try:
            meta = service["scheduleMetadata"]
            mode = meta.get("modeType", "TRAIN")
            if meta.get("inPassengerService") is False or mode not in ("TRAIN", "BUS", "REPLACEMENT_BUS"):
                continue
            temporal = service.get("temporalData") or {}
            leave = temporal.get("departure") or {}
            scheduled = _clock(leave.get("scheduleAdvertised"))
            ends = service.get("destination") or []
            if scheduled is None or not ends or temporal.get("scheduledCallType") in NO_DEPARTURE:
                continue        # it passes, or it ends here
            cancelled = bool(leave.get("isCancelled")) or temporal.get("displayAs") in ("CANCELLED", "DIVERTED")
            expected = None if cancelled else next(
                (t for f in ("realtimeActual", "realtimeForecast", "realtimeEstimate")
                 if (t := _clock(leave.get(f)))), scheduled)
            operator = meta.get("operator") or {}
            code = str(operator.get("code") or "").upper()
            coaches = (service.get("locationMetadata") or {}).get("numberOfVehicles")
            coaches = coaches if isinstance(coaches, int) and coaches > 0 else None
            destination = " & ".join(str(e["location"]["description"]) for e in ends)
            sure, possible = ("BUS", None) if mode != "TRAIN" else classes.find(
                code, station_crs, coaches, destination, f"{scheduled:%H:%M}")
            codes = ends[0]["location"].get("shortCodes") or [""]
            rows.append(BoardRow(Departure(
                station_crs=station_crs, destination=destination, scheduled=scheduled, expected=expected,
                cancelled=cancelled, operator_code=code, operator=str(operator.get("name") or ""),
                coaches=coaches, train_class=sure, possible_class=possible,
                # A train with two destinations divides: there is no single line of stops.
                ref=f"rtt:{meta['uniqueIdentity']}" if len(ends) == 1 and meta.get("uniqueIdentity") else "",
            ), str(codes[0])))
        except (AttributeError, KeyError, TypeError, IndexError):
            continue  # one bad row must not lose the board
    return rows


def fetch_board(token: str, station_crs: str, now: datetime, minutes: int) -> list[BoardRow]:
    """Trains that leave in the next `minutes`. Keeps each answer for a short time."""
    key = (hashlib.sha256(token.strip().encode()).hexdigest(), station_crs, minutes)
    saved = _boards.get(key)
    if saved and saved[0] > time.time() and saved[1][0] == now.date():
        value = saved[1][1]
    else:
        try:
            bearer, _ = access(token)
            payload = _request("Departures", BASE + "/gb-nr/location", {
                "code": station_crs, "timeFrom": now.isoformat(timespec="seconds"),
                "timeTo": (now + timedelta(minutes=minutes)).isoformat(timespec="seconds")}, bearer)
            value = parse_departures(payload, station_crs)
            _boards[key] = (time.time() + BOARD_SECONDS, (now.date(), value))
        except DataError as exc:
            value = exc
            _boards[key] = (time.time() + BOARD_FAIL_SECONDS, (now.date(), value))
        while len(_boards) > 40:
            _boards.pop(next(iter(_boards)))
    if isinstance(value, DataError):
        raise value
    return [BoardRow(replace(row.departure), row.destination_crs) for row in value]


def parse_calls(payload, d: Departure) -> list[str]:
    """The stops after this station in a /gb-nr/service answer. Empty if they do not go to the destination of `d`."""
    try:
        places = payload["service"]["locations"]
        here = [i for i, p in enumerate(places) if d.station_crs in (p["location"].get("shortCodes") or [])]
        start = next((i for i in here if _clock(((places[i].get("temporalData") or {}).get("departure") or {})
                                                .get("scheduleAdvertised")) == to_london(d.scheduled)), None)
        if start is None:
            return []
        stops = []
        for p in places[start + 1:]:
            t = p.get("temporalData") or {}
            if t.get("displayAs") in ("CALL", "TERMINATES") and t.get("scheduledCallType") not in ("OPERATIONAL_ONLY", "ADVERTISED_PICK_UP") \
                    and (t.get("arrival") or {}).get("scheduleAdvertised") and not t["arrival"].get("isCancelled"):
                stops.append(str(p["location"]["description"]))
        return stops if stops and stops[-1] == d.destination else []
    except (AttributeError, KeyError, TypeError):
        return []


def fetch_calls(token: str, d: Departure) -> list[str]:
    """The stops of one train: one request."""
    bearer, _ = access(token)
    identity = d.ref.removeprefix("rtt:").removeprefix("gb-nr:")
    return parse_calls(_request("Stops", BASE + "/gb-nr/service", {"uniqueIdentity": identity}, bearer), d)


_days: dict[tuple, set] = {}


def places_today(token: str, station_crs: str, now: datetime) -> set | None:
    """The destinations of the trains from now to the end of the day. None if this cannot be read.
    It asks again after one hour."""
    key = (station_crs, now.date(), now.hour)
    if key not in _days:
        left = 24 * 60 - 1 - (now.hour * 60 + now.minute)
        try:
            found = {row.departure.destination for row in fetch_board(token, station_crs, now, max(1, left))}
        except DataError:
            return None
        while len(_days) > 40:
            _days.pop(next(iter(_days)))
        _days[key] = found
    return _days[key]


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
    return result, {"trains": read, "special": len(result), "part": bool(error and error.status == 429)}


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
            _results[key] = (time.time() + (PART_SECONDS if _reports[key]["part"] else CACHE_SECONDS), value)
        except DataError as exc:
            _results[key] = (time.time() + FAIL_SECONDS, exc)
            _reports.pop(key, None)
            raise
        return list(value)
