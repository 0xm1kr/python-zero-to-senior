"""OpenAI adapter for chat completions."""

from __future__ import annotations

from python_tut.tutor.httpx import post_json
from python_tut.tutor.provider import Message, env_or_default


class OpenAIProvider:
    """Call OpenAI ``/v1/chat/completions`` with system + history messages."""

    def __init__(self, api_key: str) -> None:
        """Store the API key; model comes from ``OPENAI_MODEL`` env."""
        self.api_key = api_key
        self._model = env_or_default("OPENAI_MODEL", "gpt-4o-mini")

    def name(self) -> str:
        """Provider id for status logs and the frontend."""
        return "openai"

    def model(self) -> str:
        """Active model string, e.g. ``gpt-4o-mini``."""
        return self._model

    def complete(self, system: str, history: list[Message]) -> str:
        """Send *system* + *history* to OpenAI and return assistant text."""
        messages = [{"role": "system", "content": system}]
        messages.extend({"role": m.role, "content": m.content} for m in history)
        body = {
            "model": self._model,
            "messages": messages,
            "max_tokens": 1024,
            "temperature": 0.4,
        }
        resp = post_json(
            "https://api.openai.com/v1/chat/completions",
            [("Authorization", f"Bearer {self.api_key}")],
            body,
        )
        choices = resp.get("choices") or []
        if not choices:
            raise RuntimeError("OpenAI returned no choices")
        content = choices[0].get("message", {}).get("content", "")
        if not content:
            raise RuntimeError("OpenAI returned empty content")
        return content.strip()
