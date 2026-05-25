"""Anthropic Claude adapter for the Messages API."""

from __future__ import annotations

from python_tut.tutor.httpx import post_json
from python_tut.tutor.provider import Message, env_or_default


class AnthropicProvider:
    """Call Anthropic ``/v1/messages`` with a system prompt and history."""

    def __init__(self, api_key: str) -> None:
        """Store the API key; model comes from ``ANTHROPIC_MODEL`` env."""
        self.api_key = api_key
        self._model = env_or_default("ANTHROPIC_MODEL", "claude-haiku-4-5")

    def name(self) -> str:
        """Provider id for status logs and the frontend."""
        return "anthropic"

    def model(self) -> str:
        """Active model string, e.g. ``claude-haiku-4-5``."""
        return self._model

    def complete(self, system: str, history: list[Message]) -> str:
        """Send *system* + *history* to Claude and return assistant text."""
        body = {
            "model": self._model,
            "system": system,
            "messages": [{"role": m.role, "content": m.content} for m in history],
            "max_tokens": 1024,
        }
        headers = [
            ("x-api-key", self.api_key),
            ("anthropic-version", "2023-06-01"),
        ]
        resp = post_json(
            "https://api.anthropic.com/v1/messages",
            headers,
            body,
        )
        parts = [
            b.get("text", "")
            for b in resp.get("content") or []
            if b.get("type") == "text" and b.get("text")
        ]
        if not parts:
            raise RuntimeError("Anthropic returned no text content")
        return "\n\n".join(parts).strip()
