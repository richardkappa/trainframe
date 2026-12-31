"""Data for the train pictures. Public: get_snapshot, calling_points, DataError."""
from __future__ import annotations

import logging
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from concurrent.futures import TimeoutError as FutureTimeout
from dataclasses import replace
from datetime import datetime, timedelta

from .. import focus
from ..model import Departure, Settings, Snapshot, SpecialTrain, Station
from . import demo, geo, heritage, ldbws, rtt, tfl, tfl_rail
from .http import DataError
from .timeutil import like, parse_iso, to_london

__all__ = ["DataError", "calling_points", "get_snapshot", "rtt_report"]

_log = logging.getLogger(__name__)
_CENTRE = (51.5074, -0.1278)  # Charing Cross
MAX_STATIONS = 8
AHEAD = 10      # minutes: the board starts at the real time, and `now` can be the coming refresh
NEAR_FIRST = timedelta(days=7)
LIVE_SECONDS = 8        # then a London station gets the TfL timetable, so that the picture is not too late
_usual: dict[str, tuple[str, ...]] = {}         # station -> its usual destinations, from the last live board

EXAMPLE_STATIONS = ["KGX", "STP"]

def _towards_london(row: ldbws.BoardRow) -> bool:
    """Direction: does the train end nearer to central London than this station?"""
    index = geo.station_index()
    here, end = index.get(row.departure.station_crs), index.get(row.destination_crs)
    if not here or not end:
        return row.departure.destination.startswith("London ")
    return geo.distance_m(*_CENTRE, *end[1:]) < geo.distance_m(*_CENTRE, *here[1:])


def _choose(rows: list[ldbws.BoardRow], settings: Settings, now: datetime) -> list[Departure]:
    """Apply list_mode, soonest first."""
    count_mode = settings.list_mode == "count"
    minutes = 120 if count_mode else int(settings.window_minutes)
    rows, focused = focus.narrow(rows, settings, to_london(now))
    roomy = settings.big_picture == "fact"       # no large train: the list has room for more times
    rows = sorted((r for r in rows if ldbws.in_window(r.departure, now, (focus.MINUTES if count_mode else max(minutes, focus.MINUTES))
                                                      if roomy or r.departure.station_crs in focused
                                                      # and the first trains that you can catch
                                                      else minutes + settings.travel_minutes.get(r.departure.station_crs, 0))),
                  key=lambda r: r.departure.expected or r.departure.scheduled)
    if not count_mode:
        return [r.departure for r in rows]
    used: dict[tuple, int] = {}
    result = []
    for row in rows:
        group = (row.departure.station_crs, row.departure.destination if tfl.is_tram(row.departure.station_crs)
                 else _towards_london(row))
        travel = settings.travel_minutes.get(row.departure.station_crs, 0)
        if travel and ldbws.in_window(row.departure, now, travel - 1):     # it leaves before you can get there
            result.append(row.departure)                        # it does not use one of the places
            continue
        used[group] = used.get(group, 0) + 1
        if used[group] <= (focus.PER_PLACE if roomy or group[0] in focused else int(settings.per_direction)):
            result.append(row.departure)
    return result


def _manual(items: list[dict], stations: list[Station], errors: list[str]) -> list[SpecialTrain]:
    names = {n.lower() for s in stations for n in (s.name, s.crs)}
    result = []
    for item in items or []:
        try:
            when = parse_iso(item["when"])
            if when is None or not item["title"]:
                raise ValueError
            place = str(item.get("place") or "")
            here = place.strip().lower() in names       # then the time is the time at that station
            near = item.get("near")
            if not isinstance(near, bool):
                near = True if here else None
            kind = item.get("kind") if item.get("kind") in ("steam", "pullman", "other") else "other"
            result.append(SpecialTrain(str(item["title"]), when, place, kind, near, "Added by hand",
                                       time_known=here))
        except (AttributeError, KeyError, TypeError, ValueError):
            errors.append("A special train that was added by hand is not valid")
    return result


def _pick_special(items: list[SpecialTrain], now: datetime) -> SpecialTrain | None:
    """A train on a nearby line in the next 7 days wins; else the next one."""
    future = [s for s in items if s.when >= now]
    return min(future, default=None,
               key=lambda s: (not (s.near is True and s.when <= now + NEAR_FIRST),
                              not (s.watched and s.when <= now + NEAR_FIRST), s.when))


def _all_specials(settings: Settings, stations: list[Station], errors: list[str]) -> list[SpecialTrain]:
    items = _manual(settings.manual_specials, stations, errors)
    if getattr(settings, "builtin_specials", False):
        items += heritage.specials(stations)
    watch = _watch_stations(settings)
    if watch:
        names = {s.name for s in watch}
        seen = {(s.title, s.when) for s in heritage.specials(watch) if s.near} \
            if getattr(settings, "builtin_specials", False) else set()
        for s in items:
            s.watched = s.place.split(" (")[0] in names or (s.title, s.when) in seen
    return items


def _watch_stations(settings: Settings) -> list[Station]:
    """The stations that the user watches for special trains only."""
    index = geo.station_index()
    return geo.make_stations([c for c in settings.special_stations if c in index])


def _rtt_stations(stations: list[Station]) -> list[Station]:
    return [s for s in stations if not tfl.is_tram(s.crs)]


def _rtt_specials(settings: Settings, stations: list[Station], now: datetime, errors: list[str]) -> list[SpecialTrain]:
    """Specials of Realtime Trains. They are real, also when the train times are examples."""
    if not settings.rtt_token.strip():
        return []
    try:
        return rtt.find_specials(settings.rtt_token, _rtt_stations(stations), now, _watch_stations(settings))
    except DataError as exc:
        errors.append(str(exc))
        return []


def rtt_report(settings: Settings, stations: list[Station]) -> dict | None:
    if not settings.rtt_token.strip():
        return None
    return rtt.report(settings.rtt_token, _rtt_stations(stations), _watch_stations(settings))


def _resolve_stations(settings: Settings, errors: list[str]) -> list[Station]:
    """The stations in settings, or the example stations if that list is empty."""
    wanted = list(dict.fromkeys(str(c).strip().upper() for c in settings.stations or []))
    try:
        index = geo.places(wanted)
    except DataError as exc:
        errors.append(str(exc))
        index = geo.station_index()
    codes = [c for c in wanted if c in index][:MAX_STATIONS]
    if len(codes) < len(wanted):
        errors.append("Some station codes are not known" if len(wanted) <= MAX_STATIONS
                      else f"Only {MAX_STATIONS} stations are used")
    return geo.make_stations(codes or EXAMPLE_STATIONS)


def _missing(rows: list[ldbws.BoardRow], settings: Settings, now: datetime, stations: list[str]) -> list[tuple]:
    """The places of the focus times that have no train in the data."""
    result = []
    for crs, names in focus.selected(settings, to_london(now)).items():
        if crs not in stations:
            continue
        there = {focus.place(r.departure.destination) for r in rows if r.departure.station_crs == crs}
        result += [(crs, name, False) for name in names if focus.place(name) not in there]
    return result


def _live(settings: Settings, now: datetime, snap: Snapshot, errors: list[str]) -> None:
    snap.stations = _resolve_stations(settings, errors)
    if not snap.stations:
        errors.append("No station is selected")
    minutes = 120 if settings.list_mode == "count" else int(settings.window_minutes)
    if focus.active(settings, to_london(now)):
        minutes = max(minutes, focus.MINUTES)

    has_key = bool(str(settings.ldbws_key or "").strip())
    has_rtt = bool(str(settings.rtt_token or "").strip())
    used_rtt: list[str] = []        # stations that got their times from Realtime Trains

    def live(station: Station):
        """(rows, True if they are from Realtime Trains)"""
        if has_key:
            try:
                return ldbws.fetch_board(settings.ldbws_key, station.crs, now, minutes + AHEAD), False
            except DataError:
                if not has_rtt:
                    raise
        # the only source, or the second one if the departure board fails
        return rtt.fetch_board(settings.rtt_token, station.crs, now, minutes + AHEAD), True

    def planned(station: Station, problem: DataError):
        """The third source: the timetable, only for a London station. These times are not live."""
        try:
            rows = tfl_rail.fetch_backup(station, now, _usual.get(station.crs) or _places(settings) or tfl_rail.MAIN_TERMINI)
        except DataError:
            raise problem from None
        if not rows:
            raise problem
        snap.backup.append(station.crs)
        errors.append(str(problem))
        return rows

    def board(station: Station):
        try:
            if tfl.is_tram(station.crs):
                trams, buses = tfl.fetch(station, now)
                if not buses and all(r.departure.arrives for r in trams):    # the end of a line
                    try:
                        trams = tfl_rail.fetch_trams(station, now) or trams
                    except DataError:
                        pass
                return trams, buses
            if not has_key and not has_rtt:
                return tfl_rail.fetch(station, now, _places(settings)), False
            london = tfl_rail.in_london(station)
            try:
                rows, from_rtt = calls.submit(live, station).result(LIVE_SECONDS if london else None)
            except FutureTimeout:
                return planned(station, DataError("Departures: no answer in time")), False
            except DataError as exc:
                if not london:
                    raise
                return planned(station, exc), False
            if from_rtt:
                used_rtt.append(station.crs)
            if rows:
                _usual[station.crs] = tuple(p for p, _ in Counter(
                    r.departure.destination for r in rows if r.departure.ref).most_common(tfl_rail.BACKUP_PLACES))
            return rows, False
        except DataError as exc:
            return exc

    timetable = not has_key and not has_rtt and bool(settings.timetable_places.strip())
    stations = [s for s in snap.stations if has_key or has_rtt or timetable or tfl.is_tram(s.crs)]
    if len(stations) < len(snap.stations) or not (has_key or has_rtt) and not stations:
        errors.append("No Live Departure Board key is set")
    rows: list[ldbws.BoardRow] = []
    calls = ThreadPoolExecutor(max_workers=6)       # not in a "with": a call that hangs must not stop the picture
    with ThreadPoolExecutor(max_workers=6) as pool:
        for station, answer in zip(stations, pool.map(board, stations)):
            if isinstance(answer, DataError):
                errors.append(str(answer))
            else:
                rows += answer[0]
                snap.buses += [station.crs] if answer[1] else []
    calls.shutdown(wait=False)
    snap.places = sorted({(r.departure.station_crs, r.departure.destination) for r in rows if r.departure.destination})
    snap.departures = _choose(rows, settings, now)
    # No data is not the same as no train. The timetable has only some of the places.
    answered = {r.departure.station_crs for r in rows} - set(snap.backup)
    for crs, name, _ in _missing(rows, settings, now, list(answered)):
        today = rtt.places_today(settings.rtt_token, crs, to_london(now)) if has_rtt else None
        if today is None or focus.place(name) not in {focus.place(p) for p in today}:
            snap.missing.append((crs, name, today is not None))
        else:
            snap.missing.append((crs, name, False))
    snap.source = "rtt" if used_rtt else ""
    snap.timetable = timetable

    if settings.show_special:
        specials = _all_specials(settings, snap.stations, errors)
        specials += _rtt_specials(settings, snap.stations, now, errors)
        snap.specials, snap.special = specials, _pick_special(specials, now)


def calling_points(settings: Settings, departure: Departure) -> list[str]:
    """The stops of one train after its station, to its destination. Empty if they are not sure. Never raises.

    One request. The app asks only for the large train."""
    source = departure.ref.partition(":")[0]
    if source not in ("rtt", "ldbws"):
        return []
    try:
        if source == "rtt":
            return rtt.fetch_calls(settings.rtt_token, departure)
        return ldbws.fetch_calls(settings.ldbws_key, departure)
    except DataError as exc:
        _log.warning("stops: %s", exc)
    except Exception as exc:
        _log.error("calling_points failed: %s", type(exc).__name__)
    return []


def _places(settings: Settings) -> tuple[str, ...]:
    return tuple(p.strip() for p in str(settings.timetable_places or "").split(",") if p.strip())[:8]


def get_snapshot(settings: Settings, now: datetime) -> Snapshot:
    """Never raises. Times are London time, and naive only if `now` is naive."""
    snap = Snapshot(generated=now, demo=bool(settings.demo))
    errors: list[str] = []
    try:
        local_now = to_london(now)
        if settings.demo:
            snap.stations = demo.stations(settings)
            minutes = 120 if settings.list_mode == "count" else int(settings.window_minutes)
            if settings.big_picture == "fact" or focus.active(settings, local_now):
                minutes = max(minutes, focus.MINUTES)
            minutes += max(settings.travel_minutes.values(), default=0)
            rows = demo.rows(snap.stations, local_now, minutes, _places(settings))
            snap.places = sorted({(r.departure.station_crs, r.departure.destination) for r in rows})
            snap.departures = _choose(rows, settings, local_now)
            snap.missing = _missing(rows, settings, local_now, [s.crs for s in snap.stations])
            if settings.show_special:
                snap.specials = _all_specials(settings, snap.stations, errors)
                snap.specials += _rtt_specials(settings, snap.stations, local_now, errors)
                snap.special = _pick_special(snap.specials, local_now)
                if snap.special is None:
                    snap.special = demo.special(local_now, snap.stations[0].name)
                    snap.specials.append(snap.special)
        else:
            _live(settings, local_now, snap, errors)
        for departure in snap.departures:
            departure.scheduled = like(departure.scheduled, now)
            departure.expected = like(departure.expected, now)
        # copies: a special can be shared with the cache in rtt.py
        snap.specials = [replace(s, when=like(s.when, now), end=like(s.end, now)) for s in snap.specials]
        if snap.special:
            snap.special = replace(snap.special, when=like(snap.special.when, now), end=like(snap.special.end, now))
    except DataError as exc:
        errors.append(str(exc))
    except Exception as exc:  # the contract: never raise. Log the type only, not the text.
        _log.error("get_snapshot failed: %s", type(exc).__name__)
        errors.append("The train data could not be made")
    if errors:
        snap.error = "; ".join(dict.fromkeys(errors))
    return snap
