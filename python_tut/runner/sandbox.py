"""Execute Python via the public Piston API (safe for cloud deploys)."""

from __future__ import annotations

import os
import re
from typing import Any

from python_tut.runner.runner import RunResult
from python_tut.tutor.httpx import post_json

DEFAULT_PISTON_URL = "https://emkc.org/api/v2/piston/execute"
DEFAULT_PYTHON_VERSION = "3.12.0"


class SandboxRunner:
    """POST user code to Piston so it never runs inside this process."""

    def __init__(
        self,
        timeout_seconds: float = 10.0,
        url: str | None = None,
        language_version: str | None = None,
    ) -> None:
        """Read ``PISTON_URL`` / ``PISTON_PYTHON_VERSION`` when args are omitted."""
        self.timeout_seconds = timeout_seconds
        self.url = (url or os.environ.get("PISTON_URL") or DEFAULT_PISTON_URL).strip()
        self.language_version = (
            language_version
            or os.environ.get("PISTON_PYTHON_VERSION")
            or DEFAULT_PYTHON_VERSION
        ).strip()
        self._backend_label = f"sandbox ({self.url})"

    def backend(self) -> str:
        """Human-readable label for startup logs."""
        return self._backend_label

    def run(self, code: str) -> RunResult:
        """Submit *code* to Piston and translate the JSON response."""
        body = {
            "language": "python",
            "version": self.language_version,
            "files": [{"name": "main.py", "content": code}],
            "stdin": "",
            "args": [],
            "compile_timeout": int(self.timeout_seconds * 1000),
            "run_timeout": int(self.timeout_seconds * 1000),
        }
        headers = [
            ("Accept", "application/json"),
            ("User-Agent", "python-tut/1.0"),
        ]
        try:
            resp: dict[str, Any] = post_json(
                self.url,
                headers,
                body,
                timeout_seconds=self.timeout_seconds + 5,
            )
        except Exception as e:
            return RunResult(error=_sandbox_error(e))

        compile_out = resp.get("compile") or {}
        run_out = resp.get("run") or {}

        if compile_out.get("code", 0) not in (0, None):
            stderr = _phase_text(compile_out)
            return RunResult(
                stderr=stderr,
                error=_summary(stderr) or "compile failed",
            )

        stdout = _phase_text(run_out, "stdout")
        stderr = _phase_text(run_out, "stderr")
        result = RunResult(stdout=stdout, stderr=stderr)

        code_val = run_out.get("code")
        if code_val not in (0, None):
            result.error = _summary(stderr) or f"process exited with status {code_val}"
        return result


def _sandbox_error(exc: Exception) -> str:
    """Turn Piston HTTP failures into a short, actionable playground message."""
    msg = str(exc)
    lower = msg.lower()
    if "unauthorized" in lower or "whitelist" in lower:
        return (
            "sandbox: Public Piston API requires whitelist access. "
            "Set RUNNER=local for local dev, or configure PISTON_API_KEY / "
            "PISTON_URL for a self-hosted instance."
        )
    return f"sandbox: {exc}"


def _phase_text(phase: dict[str, Any], key: str = "output") -> str:
    """Extract stdout/stderr (or combined output) from a Piston phase object."""
    if phase.get(key):
        return str(phase[key])
    parts = []
    if phase.get("stdout"):
        parts.append(str(phase["stdout"]))
    if phase.get("stderr"):
        parts.append(str(phase["stderr"]))
    return "".join(parts)


def _summary(stderr: str) -> str | None:
    """Pick the first useful error line out of Piston stderr for the UI."""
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
