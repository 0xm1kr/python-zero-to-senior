"""POST /api/run — execute user Python in the configured runner."""

from __future__ import annotations

import time
from http import HTTPStatus

from python_tut.api.util import AppState, json_response, read_json_body

MAX_RUN_CODE_BYTES = 64 * 1024


def handle(state: AppState, body: bytes) -> tuple[int, bytes, str]:
    """Run submitted code through the configured runner and return stdout/stderr.

    Always responds with HTTP 200 on runner failures so the UI can render
    errors in the output panel.
    """
    try:
        data = read_json_body(body)
    except ValueError:
        return json_response(HTTPStatus.BAD_REQUEST, "bad json", content_type="text/plain")

    code = data.get("code", "")
    if not isinstance(code, str):
        return json_response(HTTPStatus.BAD_REQUEST, "bad json", content_type="text/plain")
    if len(code.encode("utf-8")) > MAX_RUN_CODE_BYTES:
        return json_response(
            HTTPStatus.REQUEST_ENTITY_TOO_LARGE,
            "code too large",
            content_type="text/plain",
        )

    start = time.perf_counter()
    result = state.runner.run(code)
    elapsed = time.perf_counter() - start

    payload = {
        "stdout": result.stdout,
        "stderr": result.stderr,
        "duration": _format_duration(elapsed),
    }
    if result.error:
        payload["error"] = result.error
    return json_response(HTTPStatus.OK, payload)


def _format_duration(seconds: float) -> str:
    """Format elapsed wall time as ``123ms`` or ``1.23s`` for the UI."""
    ms = int(seconds * 1000)
    if ms < 1000:
        return f"{ms}ms"
    return f"{seconds:.2f}s"
