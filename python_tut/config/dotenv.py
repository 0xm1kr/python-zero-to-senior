"""Load KEY=VALUE pairs from a .env file (optional). Real env vars win."""

from __future__ import annotations

import os
from pathlib import Path


def load_dotenv(path: str | Path = ".env") -> int:
    """Insert unset keys from *path* into os.environ. Returns count loaded."""
    p = Path(path)
    try:
        contents = p.read_text(encoding="utf-8")
    except FileNotFoundError:
        return 0

    loaded = 0
    for raw_line in contents.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[7:].strip()

        eq = line.find("=")
        if eq <= 0:
            continue

        key = line[:eq].strip()
        val = line[eq + 1 :].strip()
        if len(val) >= 2 and val[0] == val[-1] and val[0] in ('"', "'"):
            val = val[1:-1]

        if os.environ.get(key) is not None:
            continue
        os.environ[key] = val
        loaded += 1
    return loaded
