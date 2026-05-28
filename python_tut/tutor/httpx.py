"""Shared JSON POST helper for LLM and external HTTP calls."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Any


def post_json(
    url: str,
    headers: list[tuple[str, str]],
    body: Any,
    *,
    timeout_seconds: float = 60.0,
) -> Any:
    """POST JSON to *url* and return the decoded response body.

    Raises ``RuntimeError`` with a short message on HTTP or network failures.
    """
    data = json.dumps(body).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        method="POST",
        headers={"Content-Type": "application/json", **dict(headers)},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout_seconds) as res:
            raw = res.read()
    except urllib.error.HTTPError as e:
        snippet = e.read(2048).decode("utf-8", errors="replace").strip()
        reason = getattr(e, "reason", None) or "HTTP error"
        raise RuntimeError(f"{reason}: {snippet}") from e
    except urllib.error.URLError as e:
        raise RuntimeError(f"request: {e.reason}") from e

    try:
        return json.loads(raw.decode("utf-8"))
    except json.JSONDecodeError as e:
        raise RuntimeError(f"decode: {e}") from e
