"""Runner port and environment-based selector."""

from __future__ import annotations

import logging
import os
from dataclasses import dataclass
from typing import Protocol

log = logging.getLogger(__name__)


@dataclass
class RunResult:
    """Captured stdout/stderr plus an optional error summary for the UI."""

    stdout: str = ""
    stderr: str = ""
    error: str | None = None


class Runner(Protocol):
    """Contract for executing user-submitted Python from the playground."""

    def run(self, code: str) -> RunResult: ...
    def backend(self) -> str: ...


def from_env(timeout_seconds: float = 10.0) -> Runner:
    """Construct the configured runner from ``RUNNER`` and ``$K_SERVICE``.

    ``RUNNER=local`` shells out to ``python3`` on the host.
    ``RUNNER=sandbox`` POSTs to the Piston API.
    When unset, Cloud Run (``$K_SERVICE``) defaults to sandbox; else local.
    """
    from python_tut.runner.local import LocalRunner
    from python_tut.runner.sandbox import SandboxRunner

    raw = os.environ.get("RUNNER", "").strip().lower()
    if raw in ("sandbox", "piston"):
        return SandboxRunner(timeout_seconds=timeout_seconds)
    if raw == "local":
        return LocalRunner(timeout_seconds=timeout_seconds)
    if not raw:
        if os.environ.get("K_SERVICE"):
            return SandboxRunner(timeout_seconds=timeout_seconds)
        return LocalRunner(timeout_seconds=timeout_seconds)
    log.warning("runner: unknown RUNNER=%r, falling back to local", raw)
    return LocalRunner(timeout_seconds=timeout_seconds)
