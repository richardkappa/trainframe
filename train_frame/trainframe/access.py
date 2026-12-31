"""The access token of the picture port.

The frame firmware sends the "Access token" of a schedule as "Authorization: Bearer <token>", only to the
address of that schedule (esp32-photoframe, main/server_request.c). The token is in its own file, so damaged
settings do not change it. Each frame that a person adds has its own token, for its own address only.
"""
from __future__ import annotations

import hmac
import re
import secrets
from pathlib import Path

from .files import write_safe

_TOKEN = re.compile(r"[A-Za-z0-9_-]{32,128}")


class Access:
    def __init__(self, folder: Path, name: str = "access-token.txt"):
        file = folder / name
        try:
            self.token = file.read_text().strip()
        except (OSError, ValueError):
            self.token = ""
        if not _TOKEN.fullmatch(self.token):
            self.token = secrets.token_urlsafe(32)
            try:
                write_safe(file, self.token + "\n")
            except OSError as e:
                print(f"cannot save {name}: {type(e).__name__}", flush=True)

    def matches(self, authorization: str | None) -> bool:
        """True if this Authorization header has the token. The time does not show how much of it is correct."""
        scheme, _, given = (authorization or "").strip().partition(" ")
        same = hmac.compare_digest(given.strip().encode("utf-8", "replace"), self.token.encode())
        return same and scheme.lower() == "bearer"
