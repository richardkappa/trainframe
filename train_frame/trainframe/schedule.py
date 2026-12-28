"""The refresh times, and the wake times for the frame in the format of the esp32-photoframe firmware.

A rule is "minute hour day-of-week" (3 fields, not the usual 5), in the time zone
of the frame. Checked against main/cron.h and docs/API.md of the firmware.
"""
from __future__ import annotations

import json
from datetime import datetime, timedelta

from .model import Settings


EARLY = timedelta(minutes=3)        # a frame that wakes this early gets the picture of the coming refresh
LATE = timedelta(minutes=5)         # a frame can ask this long after its refresh time: slow Wi-Fi, a clock that is not exact
CHUNK = 15                          # with a long interval, a later request gets new train times each 15 minutes


def slot_start(s: Settings, t: datetime) -> datetime:
    """The refresh time at or before t: start_hour:00, then each interval, and end_hour:00."""
    midnight = t.replace(hour=0, minute=0, second=0, microsecond=0)
    m, first, last = t.hour * 60 + t.minute, s.start_hour * 60, s.end_hour * 60
    slot = first + (m - first) // s.interval_minutes * s.interval_minutes
    if slot < last <= m:
        slot = last
    return midnight + timedelta(minutes=slot)


def slot_number(s: Settings, t: datetime) -> int:
    """A number for the refresh time of t. In one day, it is 1 more for each refresh; each day also adds 1."""
    slot = slot_start(s, t)
    minutes = slot.hour * 60 + slot.minute - s.start_hour * 60
    return slot.toordinal() - (-minutes // s.interval_minutes)     # rounded up: end_hour:00 can be a short step


def night_of(s: Settings, t: datetime) -> datetime | None:
    """The evening of the night picture for the refresh time t, or None in the day."""
    if not getattr(s, "night_picture", False) or s.start_hour <= t.hour < s.end_hour:
        return None
    evening = t if t.hour >= s.end_hour else t - timedelta(days=1)
    return evening.replace(hour=s.end_hour, minute=0, second=0, microsecond=0)


def picture_time(s: Settings, now: datetime) -> datetime:
    """The time that a picture is for, if somebody asks for it now. Usually the refresh time."""
    slot = slot_start(s, now + EARLY)
    if evening := night_of(s, slot):
        return evening              # one picture for all the night
    late = (now - slot) // timedelta(minutes=CHUNK)
    return slot + timedelta(minutes=CHUNK * late) if late > 0 and s.interval_minutes > 20 else slot


def off_schedule(s: Settings, now: datetime) -> bool:
    """True if there is no new picture near this time: the rules of the frame do not agree with the settings."""
    slot = slot_start(s, now + EARLY)
    minute = slot.hour * 60 + slot.minute
    late = now - slot
    if late > LATE and s.interval_minutes > 20:
        late %= timedelta(minutes=CHUNK)        # picture_time() has new train times then
    return not s.start_hour * 60 <= minute <= s.end_hour * 60 or late > LATE


def to_prepare(s: Settings, now: datetime) -> datetime | None:
    """The refresh time for which the picture must be made now, or None."""
    slot = slot_start(s, now + timedelta(minutes=s.prepare_minutes))
    minute = slot.hour * 60 + slot.minute
    return slot if slot > now and s.start_hour * 60 <= minute <= s.end_hour * 60 else None


def cron_rules(s: Settings) -> list[str]:
    """First picture at start_hour:00, last picture at end_hour:00."""
    a, b, step = s.start_hour, s.end_hour, s.interval_minutes
    if step >= 60:
        n = step // 60
        rules = [f"0 {a}-{b}/{n} *" if n > 1 else f"0 {a}-{b} *"]
        if (b - a) % n:
            rules.append(f"0 {b} *")
        return rules
    hours = f"{a}-{b-1}" if b - 1 > a else f"{a}"
    return [f"*/{step} {hours} *", f"0 {b} *"]


def config_payload(s: Settings, config_format: str | None, schedule_id: str | None) -> str | None:
    """Value of the X-Config-Payload header, or None if it is not safe to send.

    Older firmware takes `rotate_cron`. Firmware that sends "X-Config-Format: 2"
    refuses `rotate_cron` and takes `rotate_schedules`; that list replaces ALL the
    schedules of the frame, so this is only for a frame that has one schedule.
    """
    rules = cron_rules(s)
    if config_format is None:
        config = {"auto_rotate": True, "rotate_cron": rules}
    elif config_format.strip() == "2" and schedule_id:
        config = {"auto_rotate": True, "rotate_schedules": [{"id": schedule_id, "cron": rules}]}
    else:
        return None
    return json.dumps({"config": config}, separators=(",", ":"))
