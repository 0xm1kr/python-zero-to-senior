"""LLM provider port and environment selection."""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Protocol


@dataclass
class Message:
    """One chat turn exchanged with the frontend and LLM adapters."""

    role: str
    content: str


class Provider(Protocol):
    """Vendor-neutral LLM adapter; implementations differ only in HTTP details."""

    def name(self) -> str: ...
    def model(self) -> str: ...
    def complete(self, system: str, history: list[Message]) -> str: ...


def env_or_default(key: str, default: str) -> str:
    """Return ``os.environ[key]`` when set and non-empty, else *default*."""
    val = os.environ.get(key, "").strip()
    return val if val else default


def select_from_env() -> Provider | None:
    """Return the highest-priority provider whose API key is set, or ``None``.

    Priority order: Google → Anthropic → OpenAI.
    """
    from python_tut.tutor.anthropic import AnthropicProvider
    from python_tut.tutor.gemini import GeminiProvider
    from python_tut.tutor.openai import OpenAIProvider

    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if key:
        return GeminiProvider(key)
    key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if key:
        return AnthropicProvider(key)
    key = os.environ.get("OPENAI_API_KEY", "").strip()
    if key:
        return OpenAIProvider(key)
    return None
