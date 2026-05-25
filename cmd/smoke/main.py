#!/usr/bin/env python3
"""Smoke-test the curriculum by POSTing each lesson's starter code to /api/run.

Usage:
    python3 cmd/smoke/main.py
    python3 cmd/smoke/main.py --base http://localhost:9000
    python3 cmd/smoke/main.py --only intro,vec

Exit 0 on success, 1 on lesson failures, 2 on infrastructure errors.
"""

from __future__ import annotations

import json
import sys
import urllib.error
import urllib.request
from typing import Any


def _arg_value(args: list[str], name: str) -> str | None:
    """Parse ``--name value`` or ``--name=value`` from *args*."""
    prefix = f"{name}="
    for i, a in enumerate(args):
        if a.startswith(prefix):
            return a[len(prefix) :]
        if a == name and i + 1 < len(args):
            return args[i + 1]
    return None


def _get_json(url: str, timeout: float = 30.0) -> Any:
    """GET *url* and decode the response body as JSON."""
    req = urllib.request.Request(url, method="GET")
    with urllib.request.urlopen(req, timeout=timeout) as res:
        return json.loads(res.read().decode("utf-8"))


def _post_json(url: str, body: dict, timeout: float = 30.0) -> Any:
    """POST JSON *body* to *url* and decode the response."""
    data = json.dumps(body).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        method="POST",
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as res:
        return json.loads(res.read().decode("utf-8"))


def _truncate(s: str, n: int) -> str:
    """Trim *s* to *n* characters, appending an ellipsis when truncated."""
    if len(s) <= n:
        return s
    return s[:n] + "…"


def main() -> int:
    """Run every lesson's starter code through ``/api/run`` and report failures."""
    args = sys.argv[1:]
    base = (_arg_value(args, "--base") or "http://localhost:8080").rstrip("/")
    only_raw = _arg_value(args, "--only") or ""
    only = {s.strip() for s in only_raw.split(",") if s.strip()}

    skip = {
        "http-server",
        "http-client",
        "middleware",
        "graceful-shutdown",
    }

    try:
        summaries = _get_json(f"{base}/api/lessons")
    except (urllib.error.URLError, json.JSONDecodeError, TimeoutError) as e:
        print(f"fetch lessons: {e}", file=sys.stderr)
        return 2

    failures: list[str] = []
    checked = 0

    for s in summaries:
        lid = s.get("id", "")
        if only and lid not in only:
            continue
        if lid in skip:
            print(f"[SKIP]  {lid}")
            continue

        try:
            lesson = _get_json(f"{base}/api/lessons/{lid}")
        except (urllib.error.URLError, json.JSONDecodeError, TimeoutError) as e:
            print(f"fetch lesson {lid}: {e}", file=sys.stderr)
            return 2

        code = (lesson.get("code") or "").strip()
        if not code:
            print(f"[EMPTY] {lid}")
            continue

        checked += 1
        try:
            r = _post_json(f"{base}/api/run", {"code": lesson.get("code", "")})
        except (urllib.error.URLError, json.JSONDecodeError, TimeoutError) as e:
            print(f"[FAIL]  {lid}  post: {e}")
            failures.append(lid)
            continue

        err = (r.get("error") or "").strip()
        if err:
            snippet = _truncate((r.get("stderr") or "").replace("\n", " "), 120)
            print(f"[FAIL]  {lid}  {err} stderr={snippet!r}")
            failures.append(lid)
        else:
            print(f"[OK]    {lid}  ({r.get('duration', '')})")

    print(f"\nchecked {checked}, failures {len(failures)}")
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
