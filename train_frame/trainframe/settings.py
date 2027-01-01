"""Load, check and save the settings. Keys go in, but never come out."""
from __future__ import annotations

import json
import os
import re
import threading
from dataclasses import asdict, dataclass, field, fields, replace
from datetime import datetime
from pathlib import Path

from .categories import CATEGORIES
from .files import write_safe
from .model import Settings

SECRETS = ("ldbws_key", "rtt_token", "photo_token")
# These are for the full app. All the other settings belong to one frame.
SHARED = ("ldbws_key", "rtt_token", "demo", "timetable_places", "manual_specials",
          "builtin_specials", "prepare_minutes", "require_token", "home_address")
INTERVALS = (15, 20, 30, 60, 120, 180)


MAX_STATIONS = 6
MAX_WATCH = 3       # stations for special trains only; more would pass the limit of Realtime Trains

LAYOUTS = {"classic": 0, "boxes1": 1, "boxes2": 2, "boxes3": 3, "boxes4": 4}      # name -> number of boxes below (or beside) the large train
MAX_BOXES = max(LAYOUTS.values())
FACT_SETS = ("turns", "fun", "nerdy")
STATION_CODE = r"[A-Z]{3}|940GZZCR[A-Z0-9]{3}"

# Version 0.2 put these trains in the list that the user changes. They are now in data/specials.json,
# so an unchanged one is removed when old settings are read.
_OLD_DATES = ("2027-02-12", "2027-03-19", "2027-04-02", "2027-04-07", "2027-05-08", "2027-09-30", "2027-10-22",
              "2027-11-06", "2027-11-13")


def _is_old_default(s) -> bool:
    return s in [{"title": "Steam British Pullman", "when": f"{d}T10:55", "place": "London Victoria (check time)",
                  "kind": "steam"} for d in _OLD_DATES]


def _upgrade(raw: dict) -> dict:
    """Settings that version 0.2 saved. They do not have the names that version 0.3 added."""
    raw = dict(raw)
    raw.pop("fact_about", None)         # version 0.28 had this option; a box fact is now always about its picture
    if isinstance(raw.get("manual_specials"), list) and "builtin_specials" not in raw:
        raw["manual_specials"] = [s for s in raw["manual_specials"] if not _is_old_default(s)]
    if raw.get("interval_minutes") == 30 and "prepare_minutes" not in raw:
        raw["interval_minutes"] = 15        # 30 was the default; the frame now asks each 15 minutes
    return raw


@dataclass
class AppSettings(Settings):
    """The shared settings and those that only the app uses."""
    night_picture: bool = True      # from end_hour to start_hour: three trains and no times
    prepare_minutes: int = 3        # make the picture this long before each refresh
    builtin_specials: bool = True   # use data/specials.json together with manual_specials
    special_hold_hours: int = 24    # a special train near home stays on the picture from this time before it; 0 = off
    special_until_hour: int = 20    # and until this hour of the day, if the time near home is not known
    background: str = "train"       # background colour of the picture
    frame_margin: int = 100         # empty pixels at the top and bottom, under the picture-frame mount; the sides get 70%
    layout: str = "classic"
    # Box 1, 2, ... of the other layouts: "special", "facts", "station" (the next station that no other box
    # shows) or "station:KGX" (this station).
    boxes: list[str] = field(default_factory=lambda: ["special", "station", "station", "station"])
    fact_set: str = "turns"         # "turns" (fun and nerdy facts), "fun" or "nerdy"
    photo_url: str = ""             # the picture address of the photo server
    photo_token: str = ""           # the access token of the photo server
    photo_times: list[dict] = field(default_factory=list)   # {"days": "all", "from": "09:00", "to": "15:00"}
    # {"days": "weekdays", "from": "07:15", "to": "08:30", "stations": {"KGX": ["Leeds"]}}: see focus.py
    focus_times: list[dict] = field(default_factory=list)
    # The types of train that the random box can show.
    random_kinds: list[str] = field(default_factory=lambda: [c for c in CATEGORIES if c != "bus"])
    push_schedule: bool = False     # let the server change the wake times of the frame
    require_token: bool = False     # the picture port answers only a request that has the access token
    home_address: str = ""          # "192.168.0.5:8765": the picture port as the frames see it; only for the page


def first_settings() -> AppSettings:
    """For a new setup only: a large train and two boxes, one with the times and one with a special train.

    The defaults above must not change: a saved file that does not have a setting gets them."""
    return AppSettings(layout="boxes2", boxes=["stations", "special", "facts", "facts"])


class SettingsError(ValueError):
    pass


def _int(v, lo, hi, name):
    if isinstance(v, bool) or not isinstance(v, (int, float, str)):
        raise SettingsError(f"{name} must be a number")
    try:
        n = int(v)
    except (ValueError, OverflowError):
        raise SettingsError(f"{name} must be a number") from None
    if not lo <= n <= hi:
        raise SettingsError(f"{name} must be from {lo} to {hi}")
    return n


def _bool(v, name):
    if not isinstance(v, bool):
        raise SettingsError(f"{name} must be on or off")
    return v


def _choice(v, choices, name):
    if v not in choices:
        raise SettingsError(f"{name} is not a valid choice")
    return v


def _text(v, name, limit=120):
    if not isinstance(v, str) or len(v) > limit or any(ord(c) < 32 for c in v):
        raise SettingsError(f"{name} is not valid")
    return v.strip()


def _specials(v):
    if not isinstance(v, list) or len(v) > 50:
        raise SettingsError("The list of special trains is not valid")
    out = []
    for s in v:
        if not isinstance(s, dict):
            raise SettingsError("The list of special trains is not valid")
        title = _text(s.get("title", ""), "The name of a special train")
        if not title:
            raise SettingsError("Each special train must have a name")
        try:
            when = datetime.fromisoformat(str(s.get("when", "")))
        except ValueError:
            raise SettingsError(f"The date of “{title}” is not valid") from None
        out.append({"title": title, "when": when.isoformat(timespec="minutes"),
                    "place": _text(s.get("place", ""), "The place of a special train"),
                    "kind": _choice(s.get("kind", "other"), ("steam", "pullman", "other"), "The type of special train")})
        if s.get("near") is not None:           # if it is not there, it is not known
            out[-1]["near"] = _bool(s["near"], "Near home")
    return sorted(out, key=lambda x: x["when"])


def _photo_times(v):
    if not isinstance(v, list) or len(v) > 8:
        raise SettingsError("The photo times are not valid (maximum 8)")
    out = []
    for r in v:
        if not isinstance(r, dict) or any(not isinstance(r.get(k), str) or not re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", r[k])
                                          for k in ("from", "to")):
            raise SettingsError("Give a start and an end for each photo time")
        if r["from"] == r["to"]:
            raise SettingsError("The start and the end of a photo time must be different")
        out.append({"days": _choice(r.get("days"), ("all", "weekdays", "weekends"), "The days"), "from": r["from"], "to": r["to"]})
    return out


def _focus_times(v):
    if not isinstance(v, list) or len(v) > 6:
        raise SettingsError("The focus times are not valid (maximum 6)")
    out = []
    for r in v:
        if not isinstance(r, dict) or any(not isinstance(r.get(k), str) or not re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", r[k])
                                          for k in ("from", "to")):
            raise SettingsError("Give a start and an end for each focus time")
        if r["from"] == r["to"]:
            raise SettingsError("The start and the end of a focus time must be different")
        stations = r.get("stations")
        if not isinstance(stations, dict) or len(stations) > MAX_STATIONS or any(
                not re.fullmatch(STATION_CODE, str(c)) or not isinstance(p, list) or len(p) > 30 for c, p in stations.items()):
            raise SettingsError("The stations of a focus time are not valid")
        chosen = {c: list(dict.fromkeys(_text(x, "A destination", 80) for x in p if x)) for c, p in stations.items()}
        chosen = {c: p for c, p in chosen.items() if p}
        if not chosen:
            raise SettingsError("Select one destination or more for each focus time")
        out.append({"days": _choice(r.get("days"), ("all", "weekdays", "weekends"), "The days"), "from": r["from"],
                    "to": r["to"], "stations": chosen})
    return out


def merge(old: AppSettings, change: dict) -> AppSettings:
    """Return new settings: old ones plus the checked change. Unknown names are refused."""
    from .render import STYLES
    from .render.styles.orange_side.inks import BACKGROUNDS
    if not isinstance(change, dict):
        raise SettingsError("The settings are not valid")
    d = asdict(old)
    clear = change.get("clear_keys") or []
    if not isinstance(clear, list) or any(k not in SECRETS for k in clear):
        raise SettingsError("clear_keys is not valid")
    for k, v in change.items():
        if k == "clear_keys":
            continue
        if k in SECRETS:
            v = _text(v, "A key", 4000)
            if v:                       # an empty box means: keep the saved key
                d[k] = v
        elif k == "stations":
            if not isinstance(v, list) or len(v) > MAX_STATIONS or \
                    any(not isinstance(c, str) or not re.fullmatch(STATION_CODE, c) for c in v):
                raise SettingsError(f"Select a maximum of {MAX_STATIONS} stations")
            d[k] = list(dict.fromkeys(v))
        elif k == "special_stations":
            if not isinstance(v, list) or len(v) > MAX_WATCH or \
                    any(not isinstance(c, str) or not re.fullmatch(r"[A-Z]{3}", c) for c in v):
                raise SettingsError(f"Select a maximum of {MAX_WATCH} stations for special trains")
            d[k] = list(dict.fromkeys(v))
        elif k == "timetable_places":
            d[k] = _text(v, "The list of places", 300).strip()
        elif k == "interval_minutes":
            d[k] = _choice(_int(v, 1, 1440, "The time between pictures"), INTERVALS, "The time between pictures")
        elif k in ("start_hour", "end_hour"):
            d[k] = _int(v, 0, 23, "The hour")
        elif k == "list_mode":
            d[k] = _choice(v, ("window", "count"), "The list type")
        elif k == "window_minutes":
            d[k] = _int(v, 5, 120, "The list time")
        elif k == "prepare_minutes":
            d[k] = _int(v, 1, 7, "The time to prepare a picture")
        elif k == "special_hold_hours":
            d[k] = _int(v, 0, 168, "The number of hours for a special train near home")
        elif k == "special_until_hour":
            d[k] = _int(v, 0, 23, "The last hour for a special train near home")
        elif k == "frame_margin":
            d[k] = _int(v, 20, 180, "The margin")
        elif k == "per_direction":
            d[k] = _int(v, 1, 6, "The number of trains")
        elif k in ("show_list", "show_special", "demo", "push_schedule", "builtin_specials", "night_picture",
                   "require_token"):
            d[k] = _bool(v, k)
        elif k == "big_picture":
            d[k] = _choice(v, ("next", "rotate", "fact"), "The large picture")
        elif k == "travel_minutes":
            if not isinstance(v, dict) or len(v) > 12 or any(not re.fullmatch(STATION_CODE, str(c)) for c in v):
                raise SettingsError("The travel times are not valid")
            times = {c: _int(m, 0, 60, "The travel time") for c, m in v.items()}
            d[k] = {c: m for c, m in times.items() if m}
        elif k == "style":
            d[k] = _choice(v, tuple(STYLES), "The style")
        elif k == "photo_url":
            d[k] = _text(v, "The address of the photo server", 500)
            if d[k] and not re.fullmatch(r"https?://[^\s/]+(/\S*)?", d[k], re.I):
                raise SettingsError("The address of the photo server must start with http:// or https://")
        elif k == "home_address":
            v = re.sub(r"^http://|/+$", "", _text(v, "The home address", 200), flags=re.I)
            if v and not re.fullmatch(r"[A-Za-z0-9]([A-Za-z0-9.-]*[A-Za-z0-9])?(:\d{1,5})?", v):
                raise SettingsError("The home address is not valid. An example is 192.168.0.5")
            d[k] = v if not v or ":" in v else v + ":8765"
        elif k == "photo_times":
            d[k] = _photo_times(v)
        elif k == "focus_times":
            d[k] = _focus_times(v)
        elif k == "random_kinds":
            if not isinstance(v, list) or not v or any(c not in CATEGORIES for c in v):
                raise SettingsError("Select one type of train or more for the random train")
            d[k] = [c for c in CATEGORIES if c in v]
        elif k == "fact_set":
            d[k] = _choice(v, FACT_SETS, "The type of facts")
        elif k == "layout":
            d[k] = _choice(v, tuple(LAYOUTS), "The layout")
        elif k == "boxes":
            if not isinstance(v, list) or len(v) != MAX_BOXES or \
                    any(not isinstance(b, str) or not re.fullmatch(rf"special|facts|stations(:({STATION_CODE})(,({STATION_CODE})){{0,5}})?|station(:({STATION_CODE}))?", b) for b in v):
                raise SettingsError("The contents of the boxes are not valid")
            d[k] = list(v)
        elif k == "background":
            d[k] = _choice(v, tuple(BACKGROUNDS), "The background")
        elif k == "manual_specials":
            d[k] = _specials(v)
        else:
            raise SettingsError(f"Unknown setting: {str(k)[:40]}")
    for k in clear:
        d[k] = ""
    if d["start_hour"] >= d["end_hour"]:
        raise SettingsError("The first picture must be before the last picture")
    return AppSettings(**d)


def public(s: AppSettings) -> dict:
    """The settings for the web page. A key becomes only "is there a key"."""
    d = asdict(s)
    for k in SECRETS:
        d[k + "_set"] = bool(d.pop(k))
    return d


def redact(text: str, s: Settings) -> str:
    for k in SECRETS:
        if getattr(s, k):
            text = text.replace(getattr(s, k), "[key]")
    return text


def _keep_good(raw: dict) -> tuple[AppSettings, list[str]]:
    """The saved settings, and the names of those that are not valid. A bad one gets its default; the others stay."""
    def attempt(old, change):
        try:
            return merge(old, change)
        except (ValueError, TypeError, AttributeError):
            return None

    default = AppSettings()
    if new := attempt(default, raw):
        return new, []
    value, bad = default, []
    hours = {k: raw[k] for k in ("start_hour", "end_hour") if k in raw}     # these two are checked together
    if new := attempt(value, hours):
        value = new
    else:
        hours = {}
    for k, v in raw.items():
        if k in hours:
            continue
        if new := attempt(value, {k: v}):
            value = new
            continue
        bad.append(k)
        if isinstance(v, list):         # keep the good rows, for example of the special trains
            rows = [r for r in v if attempt(default, {k: [r]})]
            value = attempt(value, {k: rows}) or value
    return value, bad


class Store:
    """settings.json in the data folder. Only the owner of the process can read it."""

    def __init__(self, folder: str | Path, name: str = "settings.json"):
        self.path = Path(folder) / name
        self._lock = threading.Lock()
        self.problems: list[str] = []       # the names of the saved settings that were not valid; a save clears it
        self._value = self._load()

    def _load(self) -> AppSettings:
        try:
            text = self.path.read_text()
        except FileNotFoundError:
            return first_settings()
        except ValueError:              # not text
            text = ""
        try:
            raw = _upgrade(json.loads(text))
        except (ValueError, TypeError, AttributeError) as e:
            print(f"{self.path.name} is not valid ({type(e).__name__}); the default settings are used", flush=True)
            self.problems = ["all"]
            try:                        # keep the file, so that a save does not lose it
                os.replace(self.path, self.path.with_suffix(".bad"))
            except OSError:
                pass
            return AppSettings()
        known = {f.name for f in fields(AppSettings)}
        value, self.problems = _keep_good({k: v for k, v in raw.items() if k in known})
        if self.problems:
            print(f"{self.path.name}: these settings are not valid and have their default value: {', '.join(self.problems)}",
                  flush=True)
            try:                        # the next save replaces the bad values
                write_safe(self.path.with_suffix(".bad"), text)
            except OSError:
                pass
        return value

    def get(self) -> AppSettings:
        with self._lock:
            return self._value

    def update(self, change: dict) -> AppSettings:
        with self._lock:
            new = merge(self._value, change)
            self._write(new)
            self._value, self.problems = new, []
            return new

    def _write(self, value: AppSettings) -> None:
        write_safe(self.path, json.dumps(asdict(value), indent=1))


class FrameStore(Store):
    """The settings of one more frame, in its own file. Those for the full app come from settings.json."""

    def __init__(self, main: Store, key: str, first: AppSettings | None = None):
        """`first`: the settings of a new frame. A file that is there already stays."""
        self.main = main
        super().__init__(main.path.parent, f"settings-{key}.json")
        self._keep_special_stations()
        if first and not self.path.exists():
            default = AppSettings()
            self._value = replace(first, **{k: getattr(default, k) for k in SHARED})
            self._write(self._value)

    def _keep_special_stations(self) -> None:
        """Up to version 1.0.0 one list of stations for special trains was for all frames. The frame keeps that list."""
        try:
            raw = json.loads(self.path.read_text())
        except (OSError, ValueError):
            return
        if isinstance(raw, dict) and "special_stations" not in raw:
            self._value = replace(self._value, special_stations=list(self.main.get().special_stations))
            self._write(self._value)

    def get(self) -> AppSettings:
        shared = self.main.get()
        return replace(super().get(), **{k: getattr(shared, k) for k in SHARED})

    def update(self, change: dict) -> AppSettings:
        clear = change.get("clear_keys")
        if any(k in SHARED for k in [*change, *(clear if isinstance(clear, list) else [])]):
            raise SettingsError("This setting is for the full app, not for one frame")
        super().update(change)
        return self.get()

    def _write(self, value: AppSettings) -> None:
        write_safe(self.path, json.dumps({k: v for k, v in asdict(value).items() if k not in SHARED}, indent=1))
