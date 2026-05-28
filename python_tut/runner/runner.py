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


def _e2b_configured() -> bool:
    return bool(os.environ.get("E2B_API_KEY", "").strip())


def _cloud_runtime() -> bool:
    return bool(os.environ.get("K_SERVICE"))


def from_env(timeout_seconds: float = 10.0) -> Runner:
    """Construct the configured runner from ``RUNNER`` and environment.

    ``RUNNER=local`` shells out to ``python3`` on the host.
    ``RUNNER=e2b`` executes code in an E2B code-interpreter sandbox.
    When unset, Cloud Run defaults to E2B; elsewhere use E2B if
    ``E2B_API_KEY`` is set, else local.
    """
    from python_tut.runner.e2b import E2BRunner
    from python_tut.runner.local import LocalRunner

    raw = os.environ.get("RUNNER", "").strip().lower()
    if raw == "e2b":
        return E2BRunner(timeout_seconds=timeout_seconds)
    if raw == "local":
        if _cloud_runtime():
            log.warning(
                "runner: RUNNER=local on Cloud Run executes untrusted code in "
                "this container — use RUNNER=e2b with E2B_API_KEY instead",
            )
        return LocalRunner(timeout_seconds=timeout_seconds)
    if not raw:
        if _cloud_runtime() or _e2b_configured():
            return E2BRunner(timeout_seconds=timeout_seconds)
        return LocalRunner(timeout_seconds=timeout_seconds)
    log.warning("runner: unknown RUNNER=%r, falling back to local", raw)
    return LocalRunner(timeout_seconds=timeout_seconds)
