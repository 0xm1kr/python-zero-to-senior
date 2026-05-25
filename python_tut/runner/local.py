"""Execute Python source via python3 in a temp directory (dev only)."""

from __future__ import annotations

import logging
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

from python_tut.runner.runner import RunResult

log = logging.getLogger(__name__)

_MIN_VERSION = (3, 12)
_CANDIDATES = ("python3.13", "python3.12", "python3.11", "python3")


def resolve_python_bin(explicit: str | None = None) -> str:
    """Pick a Python executable for the playground runner.

    Precedence: explicit arg → ``PYTHON_BIN`` env → first candidate on
    ``PATH`` with version ≥ 3.12 → ``sys.executable`` if new enough →
    ``python3``.
    """
    if explicit and explicit.strip():
        return explicit.strip()
    env = os.environ.get("PYTHON_BIN", "").strip()
    if env:
        return env

    for name in _CANDIDATES:
        path = shutil.which(name)
        if path and _version_at_least(path, _MIN_VERSION):
            return path

    if _version_at_least(sys.executable, _MIN_VERSION):
        return sys.executable

    for name in _CANDIDATES:
        path = shutil.which(name)
        if path:
            log.warning(
                "no Python %s.%s+ on PATH; falling back to %s",
                *_MIN_VERSION,
                path,
            )
            return path

    return "python3"


def _version_at_least(python_bin: str, minimum: tuple[int, int]) -> bool:
    """Return True if *python_bin* reports ``sys.version_info >= minimum``."""
    try:
        out = subprocess.run(
            [python_bin, "-c", "import sys; print(sys.version_info[:2])"],
            capture_output=True,
            text=True,
            timeout=5,
            check=True,
        )
        major, minor = map(int, out.stdout.strip().strip("()").split(", "))
        return (major, minor) >= minimum
    except (OSError, subprocess.SubprocessError, ValueError):
        return False


class LocalRunner:
    """Runs untrusted code with server privileges — local dev only."""

    def __init__(
        self,
        timeout_seconds: float = 10.0,
        python_bin: str | None = None,
    ) -> None:
        """Configure timeout and optional explicit Python binary path."""
        self.timeout_seconds = timeout_seconds
        self.python_bin = resolve_python_bin(python_bin)

    def backend(self) -> str:
        """Human-readable label for startup logs."""
        return f"local ({self.python_bin})"

    def run(self, code: str) -> RunResult:
        """Write *code* to a temp ``main.py``, execute it, then delete the dir."""
        try:
            dir_path = _tempdir()
        except OSError as e:
            return RunResult(error=str(e))

        try:
            src = dir_path / "main.py"
            src.write_text(code, encoding="utf-8")
            return self._execute(src)
        finally:
            shutil.rmtree(dir_path, ignore_errors=True)

    def _execute(self, src: Path) -> RunResult:
        """Run *src* as a script and map subprocess output to ``RunResult``."""
        try:
            proc = subprocess.run(
                [self.python_bin, str(src)],
                capture_output=True,
                text=True,
                timeout=self.timeout_seconds,
                cwd=src.parent,
                stdin=subprocess.DEVNULL,
            )
        except subprocess.TimeoutExpired:
            return RunResult(
                error=f"execution timed out after {self.timeout_seconds:g}s",
            )
        except OSError as e:
            return RunResult(error=f"exec: {e}")

        result = RunResult(
            stdout=proc.stdout or "",
            stderr=proc.stderr or "",
        )
        if proc.returncode != 0:
            msg = (
                f"process exited with status {proc.returncode}"
                if proc.returncode is not None
                else "process terminated by signal"
            )
            result.error = msg
        return result


def _tempdir() -> Path:
    """Create a uniquely named directory under ``$TMPDIR`` (or ``/tmp``)."""
    base = Path(os.environ.get("TMPDIR", "/tmp"))
    name = f"python-tut-{time.time_ns():x}"
    path = base / name
    path.mkdir(parents=True, exist_ok=True)
    return path
