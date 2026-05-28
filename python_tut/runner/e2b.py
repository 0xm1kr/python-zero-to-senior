"""Execute Python in an E2B code-interpreter sandbox (safe for cloud deploys)."""

from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.request
from typing import Any

from python_tut.runner.runner import RunResult

DEFAULT_API_URL = "https://api.e2b.app"
DEFAULT_TEMPLATE = "code-interpreter-v1"
DEFAULT_DOMAIN = "e2b.app"
JUPYTER_PORT = 49999


class E2BRunner:
    """Create a short-lived E2B sandbox, run code, then kill it."""

    def __init__(self, timeout_seconds: float = 10.0) -> None:
        """Read ``E2B_*`` environment variables when args are omitted."""
        self.timeout_seconds = timeout_seconds
        self.api_key = os.environ.get("E2B_API_KEY", "").strip()
        self.api_url = (
            os.environ.get("E2B_API_URL") or DEFAULT_API_URL
        ).strip().rstrip("/")
        self.template_id = (
            os.environ.get("E2B_TEMPLATE") or DEFAULT_TEMPLATE
        ).strip()
        self._backend_label = f"e2b ({self.template_id})"

    def backend(self) -> str:
        """Human-readable label for startup logs."""
        return self._backend_label

    def run(self, code: str) -> RunResult:
        """Run *code* inside a fresh E2B sandbox."""
        if not self.api_key:
            return RunResult(
                error=(
                    "e2b: E2B_API_KEY is not configured. "
                    "Get a key at https://e2b.dev/dashboard"
                ),
            )

        sandbox_id: str | None = None
        try:
            sandbox = self._create_sandbox()
            sandbox_id = str(sandbox["sandboxID"])
            return self._execute_in_sandbox(sandbox, code)
        except Exception as e:
            return RunResult(error=f"e2b: {e}")
        finally:
            if sandbox_id:
                self._kill_sandbox(sandbox_id)

    def _create_sandbox(self) -> dict[str, Any]:
        """Provision a code-interpreter sandbox from the configured template."""
        body = {
            "templateID": self.template_id,
            "timeout": max(int(self.timeout_seconds) + 15, 30),
        }
        return _request_json(
            "POST",
            f"{self.api_url}/sandboxes",
            self._api_headers(),
            body,
            timeout_seconds=self.timeout_seconds + 30,
            expected=(201,),
        )

    def _execute_in_sandbox(self, sandbox: dict[str, Any], code: str) -> RunResult:
        """POST user code to the sandbox Jupyter ``/execute`` endpoint."""
        sandbox_id = str(sandbox["sandboxID"])
        domain = str(sandbox.get("domain") or DEFAULT_DOMAIN)
        url = f"https://{JUPYTER_PORT}-{sandbox_id}.{domain}/execute"
        headers = self._sandbox_headers(sandbox)
        body = {"code": code, "language": "python"}
        execution = _stream_execute(
            url,
            headers,
            body,
            timeout_seconds=self.timeout_seconds + 5,
        )
        return _execution_to_result(execution)

    def _kill_sandbox(self, sandbox_id: str) -> None:
        """Best-effort cleanup so we do not leak billable sandboxes."""
        try:
            _request_json(
                "DELETE",
                f"{self.api_url}/sandboxes/{sandbox_id}",
                self._api_headers(),
                timeout_seconds=10,
                expected=(204, 404),
            )
        except Exception:
            pass

    def _api_headers(self) -> list[tuple[str, str]]:
        return [("X-API-Key", self.api_key)]

    def _sandbox_headers(self, sandbox: dict[str, Any]) -> list[tuple[str, str]]:
        headers = [("Content-Type", "application/json")]
        token = sandbox.get("envdAccessToken")
        if token:
            headers.append(("X-Access-Token", str(token)))
        traffic = sandbox.get("trafficAccessToken")
        if traffic:
            headers.append(("E2B-Traffic-Access-Token", str(traffic)))
        return headers


def _execution_to_result(execution: dict[str, Any]) -> RunResult:
    """Map E2B execution JSON events into the playground result shape."""
    logs = execution.get("logs") or {}
    stdout = "".join(logs.get("stdout") or [])
    stderr = "".join(logs.get("stderr") or [])

    for item in execution.get("results") or []:
        if item.get("is_main_result") and item.get("text"):
            if stdout and not stdout.endswith("\n"):
                stdout += "\n"
            stdout += str(item["text"])
            break

    err = execution.get("error")
    if err:
        name = str(err.get("name") or "Error")
        value = str(err.get("value") or "execution failed")
        summary = f"{name}: {value}"
        traceback = str(err.get("traceback") or "")
        if traceback and summary not in traceback:
            stderr = (stderr + "\n" + traceback).strip()
        return RunResult(stdout=stdout, stderr=stderr, error=_summary(stderr) or summary)

    return RunResult(stdout=stdout, stderr=stderr)


def _stream_execute(
    url: str,
    headers: list[tuple[str, str]],
    body: dict[str, Any],
    *,
    timeout_seconds: float,
) -> dict[str, Any]:
    """Read NDJSON lines from the code-interpreter ``/execute`` stream."""
    data = json.dumps(body).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        method="POST",
        headers=dict(headers),
    )
    execution: dict[str, Any] = {
        "results": [],
        "logs": {"stdout": [], "stderr": []},
        "error": None,
    }

    try:
        with urllib.request.urlopen(req, timeout=timeout_seconds) as res:
            if res.status >= 400:
                snippet = res.read(2048).decode("utf-8", errors="replace").strip()
                raise RuntimeError(f"HTTP {res.status}: {snippet}")
            for raw_line in res:
                line = raw_line.decode("utf-8", errors="replace").strip()
                if line:
                    _parse_execute_line(execution, line)
    except urllib.error.HTTPError as e:
        snippet = e.read(2048).decode("utf-8", errors="replace").strip()
        raise RuntimeError(f"{getattr(e, 'reason', 'HTTP error')}: {snippet}") from e
    except urllib.error.URLError as e:
        raise RuntimeError(f"request: {e.reason}") from e

    return execution


def _parse_execute_line(execution: dict[str, Any], line: str) -> None:
    """Append one streamed event from ``/execute`` into *execution*."""
    event = json.loads(line)
    kind = event.pop("type", "")
    if kind == "stdout":
        execution["logs"]["stdout"].append(str(event.get("text") or ""))
    elif kind == "stderr":
        execution["logs"]["stderr"].append(str(event.get("text") or ""))
    elif kind == "result":
        event["is_main_result"] = bool(event.get("is_main_result"))
        execution["results"].append(event)
    elif kind == "error":
        execution["error"] = {
            "name": event.get("name", "Error"),
            "value": event.get("value", ""),
            "traceback": event.get("traceback", ""),
        }


def _request_json(
    method: str,
    url: str,
    headers: list[tuple[str, str]],
    body: dict[str, Any] | None = None,
    *,
    timeout_seconds: float = 60.0,
    expected: tuple[int, ...] = (200,),
) -> dict[str, Any]:
    """Issue an HTTP request and decode a JSON object response."""
    payload = None if body is None else json.dumps(body).encode("utf-8")
    req_headers = dict(headers)
    if payload is not None:
        req_headers.setdefault("Content-Type", "application/json")
    req = urllib.request.Request(url, data=payload, method=method, headers=req_headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout_seconds) as res:
            status = res.status
            raw = res.read()
    except urllib.error.HTTPError as e:
        snippet = e.read(2048).decode("utf-8", errors="replace").strip()
        raise RuntimeError(f"{getattr(e, 'reason', 'HTTP error')}: {snippet}") from e
    except urllib.error.URLError as e:
        raise RuntimeError(f"request: {e.reason}") from e

    if status not in expected:
        snippet = raw.decode("utf-8", errors="replace").strip()
        raise RuntimeError(f"HTTP {status}: {snippet}")

    if not raw:
        return {}
    try:
        parsed = json.loads(raw.decode("utf-8"))
    except json.JSONDecodeError as e:
        raise RuntimeError(f"decode: {e}") from e
    if not isinstance(parsed, dict):
        raise RuntimeError("expected JSON object response")
    return parsed


def _summary(stderr: str) -> str | None:
    """Pick the first useful error line out of stderr for the UI."""
    for line in stderr.splitlines():
        t = line.strip()
        if re.match(r"(SyntaxError|IndentationError|NameError|TypeError|Error):", t):
            return t
        if t.startswith("Traceback"):
            continue
        if "Error:" in t or "Exception:" in t:
            return t
    for line in stderr.splitlines():
        t = line.strip()
        if t:
            return t
    return None
