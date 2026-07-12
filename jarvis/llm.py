"""Optional Claude-powered fallback for open-ended questions.

Only used when the ``anthropic`` package is installed and ANTHROPIC_API_KEY
is set; Jarvis works fully offline without it.
"""

from __future__ import annotations

import os

_SYSTEM_PROMPT = (
    "You are Jarvis, a concise personal assistant. Answer briefly and "
    "directly; use plain text, not markdown."
)


class ClaudeFallback:
    """Answers anything the rule-based skills didn't claim."""

    def __init__(self, model: str = "claude-sonnet-5") -> None:
        self._model = model
        self._client = None

    @staticmethod
    def available() -> bool:
        if not os.environ.get("ANTHROPIC_API_KEY"):
            return False
        try:
            import anthropic  # noqa: F401
        except ImportError:
            return False
        return True

    def ask(self, text: str) -> str:
        import anthropic

        if self._client is None:
            self._client = anthropic.Anthropic()
        response = self._client.messages.create(
            model=self._model,
            max_tokens=1024,
            system=_SYSTEM_PROMPT,
            messages=[{"role": "user", "content": text}],
        )
        return "".join(
            block.text for block in response.content if block.type == "text"
        ).strip()
