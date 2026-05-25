#!/usr/bin/env python3
"""Composition root for the Python tutorial app."""

from __future__ import annotations

import logging
import os
import signal
import sys
import threading
from pathlib import Path

from python_tut.api.server import make_server
from python_tut.api.util import AppState
from python_tut.config.dotenv import load_dotenv
from python_tut.lesson import InMemoryRepository, catalog
from python_tut.runner import from_env
from python_tut.tutor import Service, select_from_env

ROOT = Path(__file__).resolve().parent
WEB_ROOT = ROOT / "web"


def _parse_addr_flag(argv: list[str]) -> str | None:
    """Return the value passed via ``-addr`` / ``--addr`` from *argv*, if any."""
    args = iter(argv)
    for a in args:
        if a.startswith("--addr="):
            return a.split("=", 1)[1]
        if a.startswith("-addr="):
            return a.split("=", 1)[1]
        if a in ("-addr", "--addr"):
            return next(args, None)
    return None


def resolve_addr(flag: str | None) -> str:
    """Pick the listen address: CLI flag → ``$PORT`` → ``:8080``."""
    if flag and flag.strip():
        raw = flag.strip()
    elif port := os.environ.get("PORT", "").strip():
        raw = f":{port}"
    else:
        raw = ":8080"
    if raw.startswith(":"):
        return raw
    return raw


def main(argv: list[str] | None = None) -> int:
    """Load config, wire domain objects, and serve until SIGINT/SIGTERM."""
    argv = list(sys.argv[1:] if argv is None else argv)

    logging.basicConfig(
        level=logging.INFO,
        format="%(message)s",
    )
    log = logging.getLogger(__name__)

    loaded = load_dotenv(ROOT / ".env")
    if loaded:
        log.info("loaded %d entries from .env", loaded)

    addr = resolve_addr(_parse_addr_flag(argv))

    lessons = InMemoryRepository(catalog())
    code_runner = from_env(timeout_seconds=10.0)
    provider = select_from_env()
    chat = Service(provider, lessons)

    log.info("code runner: %s", code_runner.backend())
    status = chat.status()
    if status.available:
        log.info("AI chat enabled via %s (%s)", status.provider, status.model)
    else:
        log.info(
            "AI chat disabled: %s",
            status.hint or "(no provider)",
        )

    state = AppState(
        lessons=lessons,
        runner=code_runner,
        tutor=chat,
        web_root=WEB_ROOT,
    )
    server = make_server(addr, state)
    host, port = server.server_address[:2]
    log.info("Python tutorial listening on http://%s:%s", host, port)

    stop = threading.Event()

    def _shutdown(signum: int, _frame) -> None:
        """Drain in-flight requests, then stop ``serve_forever``."""
        log.info("shutdown signal received, draining...")
        stop.set()
        threading.Thread(target=server.shutdown, daemon=True).start()

    signal.signal(signal.SIGINT, _shutdown)
    signal.signal(signal.SIGTERM, _shutdown)

    try:
        server.serve_forever(poll_interval=0.5)
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
        log.info("bye")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
