"""At the photo times, the frame gets a picture from the photo server of the user, not the trains."""
from __future__ import annotations

import re
import threading
import time
import urllib.request
from datetime import datetime, timedelta

from .data.http import _opener          # it does not follow redirects
from .schedule import EARLY

MAX_BYTES = 20_000_000
TIMEOUT = 15            # seconds for all of the photo; the frame stops after 30 seconds without data
# The types that the frame asks for (FRAME_IMAGE_ACCEPT in the firmware), and the first bytes of each.
TYPES = {"image/png": (b"\x89PNG\r\n\x1a\n",), "image/jpeg": (b"\xff\xd8\xff",), "image/bmp": (b"BM",),
         "application/x-epdgz": (b"\x1f\x8b",)}
_busy = threading.BoundedSemaphore(4)       # a photo server that does not answer cannot collect threads
_DAYS = {"all": range(7), "weekdays": range(5), "weekends": range(5, 7)}     # Monday is 0


def _minutes(hhmm: str) -> int:
    return int(hhmm[:2]) * 60 + int(hhmm[3:])


def photo_time(times: list[dict], now: datetime) -> bool:
    """True in one of the times. A time that ends before it starts goes past midnight; its day is the first day."""
    t = now + EARLY             # a frame can wake a short time early
    m = t.hour * 60 + t.minute
    for row in times:
        start, end, days = _minutes(row["from"]), _minutes(row["to"]), _DAYS[row["days"]]
        if start < end:
            if start <= m < end and t.weekday() in days:
                return True
        elif (m >= start and t.weekday() in days) or (m < end and (t - timedelta(days=1)).weekday() in days):
            return True
    return False


def _is_picture(ctype: str, body: bytes) -> bool:
    return any(body.startswith(m) for m in TYPES.get(ctype, ()))


def _get(url: str, send: dict, deadline: float) -> tuple[bytes, str, dict] | None:
    with _opener.open(urllib.request.Request(url, headers=send), timeout=TIMEOUT) as r:
        ctype = r.headers.get_content_type()
        if r.status != 200 or ctype not in TYPES:
            print("photos: the answer of the photo server is not a picture", flush=True)
            return None
        body = bytearray()
        while block := r.read1(65536):
            body += block
            if len(body) > MAX_BYTES or time.monotonic() > deadline:
                print("photos: the picture is too large or too slow", flush=True)
                return None
        if r.length:                # the connection stopped before the end of the picture
            print("photos: the picture is not complete", flush=True)
            return None
        image_id = r.headers.get("X-Image-Id", "")
    if not _is_picture(ctype, bytes(body[:16])):
        print("photos: the answer of the photo server is not a picture", flush=True)
        return None
    # No other header goes to the frame. X-Config-Payload would let the photo server change the frame.
    return bytes(body), ctype, {"X-Image-Id": image_id} if re.fullmatch(r"[A-Za-z0-9_-]{1,64}", image_id) else {}


def fetch(url: str, headers, token: str = "", limit: float = TIMEOUT) -> tuple[bytes, str, dict] | None:
    """Get the photo with the headers of the frame. Returns (body, type, headers for the frame), or None.

    `token` is the access token of the photo server; without it, the Authorization header in `headers` is used.
    A redirect is an error, so the token and the headers go only to the address in the settings.
    """
    send = {k: v for k, v in headers.items()
            if k.lower() in ("user-agent", "accept") or (k.lower() == "authorization" and not token)
            or (k.lower().startswith("x-") and not k.lower().startswith(("x-forwarded", "x-config")))}
    if token:
        send["Authorization"] = f"Bearer {token}"
    found = []

    def work():
        try:
            found.append(_get(url, send, time.monotonic() + limit))
        except Exception as e:      # no photo: the frame gets the trains
            print(f"photos: {type(e).__name__}", flush=True)
        finally:
            _busy.release()

    # A thread, because the name look-up and slow headers have no total time limit.
    if not _busy.acquire(blocking=False):
        print("photos: too many requests wait for the photo server", flush=True)
        return None
    worker = threading.Thread(target=work, daemon=True, name="photo")
    worker.start()
    worker.join(limit)
    if worker.is_alive():
        print("photos: the photo server is too slow", flush=True)
        return None
    return found[0] if found else None
