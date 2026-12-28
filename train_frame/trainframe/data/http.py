"""Small JSON-over-HTTPS client (standard library only).

Error text is always written here, never copied from the request, so that a key
or the home address cannot reach a log or the web page. Redirects are refused,
because urllib would send the key header on to the new host.
"""
from __future__ import annotations

import json
import urllib.error
import urllib.parse
import urllib.request

USER_AGENT = "train-frame/1.0 (personal e-ink train picture)"
TIMEOUT = 10
MAX_BYTES = 20_000_000


class DataError(Exception):
    """A problem with a data source. str() is safe to show to the user."""

    def __init__(self, message: str, status: int | None = None):
        super().__init__(message)
        self.status = status


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


_opener = urllib.request.build_opener(_NoRedirect)


def get_json(service: str, url: str, params: dict | None = None,
             headers: dict | None = None, timeout: float = TIMEOUT):
    """GET a URL and return decoded JSON, or None for 204 No Content."""
    if params:
        url += "?" + urllib.parse.urlencode(params)
    try:
        request = urllib.request.Request(
            url, headers={"User-Agent": USER_AGENT, "Accept": "application/json", **(headers or {})})
        with _opener.open(request, timeout=timeout) as response:
            if response.status == 204:
                return None
            body = response.read(MAX_BYTES + 1)
    except urllib.error.HTTPError as exc:
        reason = {401: "the key was refused", 403: "access was refused",
                  404: "not found", 429: "too many requests"}.get(exc.code, "server error")
        raise DataError(f"{service}: {reason} (HTTP {exc.code})", exc.code) from None
    except Exception:  # DNS, TLS, timeout, bad header value (which would quote the key)
        raise DataError(f"{service}: no connection") from None
    if len(body) > MAX_BYTES:
        raise DataError(f"{service}: the answer was too large")
    try:
        return json.loads(body)
    except ValueError:
        raise DataError(f"{service}: the answer was not valid JSON") from None
