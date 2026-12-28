"""Time helpers. All railway times are Europe/London."""
from __future__ import annotations

from datetime import date, datetime, timedelta


def london():
    from zoneinfo import ZoneInfo  # needs system tz data or the "tzdata" package
    return ZoneInfo("Europe/London")


def to_london(value: datetime) -> datetime:
    """Aware London time. A naive value is taken to be London time already."""
    tz = london()
    return value.replace(tzinfo=tz) if value.tzinfo is None else value.astimezone(tz)


def like(value: datetime | None, reference: datetime) -> datetime | None:
    """Return value naive if the caller's `now` was naive, else aware."""
    if value is None or reference.tzinfo is not None:
        return value
    return value.replace(tzinfo=None)


def clock_near(text: str | None, reference: datetime) -> datetime | None:
    """Turn 'HH:MM' into the London datetime nearest to `reference` (handles midnight)."""
    try:
        hour, minute = (text or "").strip().rstrip("*").split(":")
        hour, minute = int(hour), int(minute)
        day: date = reference.date()
        options = [
            datetime(d.year, d.month, d.day, hour, minute, tzinfo=reference.tzinfo)
            for d in (day - timedelta(days=1), day, day + timedelta(days=1))
        ]
    except ValueError:
        return None
    return min(options, key=lambda t: abs(t - reference))


def parse_iso(text) -> datetime | None:
    if not isinstance(text, str) or not text:
        return None
    try:
        return to_london(datetime.fromisoformat(text.strip().replace("Z", "+00:00")))
    except ValueError:
        return None
