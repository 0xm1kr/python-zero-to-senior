"""Google Gemini adapter for the Generative Language API."""

from __future__ import annotations

from python_tut.tutor.httpx import post_json
from python_tut.tutor.provider import Message, env_or_default


class GeminiProvider:
    """Call Gemini ``generateContent`` with a system instruction and history."""

    def __init__(self, api_key: str) -> None:
        """Store the API key; model comes from ``GEMINI_MODEL`` env."""
        self.api_key = api_key
        self._model = env_or_default("GEMINI_MODEL", "gemini-2.5-flash")

    def name(self) -> str:
        """Provider id for status logs and the frontend."""
        return "google"

    def model(self) -> str:
        """Active model string, e.g. ``gemini-2.5-flash``."""
        return self._model

    def complete(self, system: str, history: list[Message]) -> str:
        """Send *system* + *history* to Gemini and return assistant text."""
        contents = []
        for m in history:
            role = "model" if m.role == "assistant" else m.role
            contents.append({"role": role, "parts": [{"text": m.content}]})

        body = {
            "contents": contents,
            "systemInstruction": {"parts": [{"text": system}]},
            "generationConfig": {"maxOutputTokens": 1024, "temperature": 0.4},
        }
        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{self._model}:generateContent"
        )
        resp = post_json(url, [("x-goog-api-key", self.api_key)], body)

        feedback = resp.get("promptFeedback") or {}
        block = (feedback.get("blockReason") or "").strip()
        if block:
            raise RuntimeError(f"Gemini blocked the prompt: {block}")

        candidates = resp.get("candidates") or []
        if not candidates:
            raise RuntimeError("Gemini returned no candidates")

        first = candidates[0]
        parts = first.get("content", {}).get("parts") or []
        texts = [p.get("text", "") for p in parts if p.get("text")]
        if not texts:
            reason = first.get("finishReason", "")
            raise RuntimeError(f"Gemini returned empty content (finish reason: {reason})")
        return "\n\n".join(texts).strip()
