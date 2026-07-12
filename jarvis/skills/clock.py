"""Time and date skill."""

from __future__ import annotations

import datetime as _dt

from jarvis.skills.base import Skill


class ClockSkill(Skill):
    name = "clock"
    description = "Tell the current time and date ('what time is it', 'what's today's date')."

    _TIME_WORDS = ("what time", "current time", "time is it", "tell me the time")
    _DATE_WORDS = ("what date", "what day", "today's date", "current date", "date today")

    def __init__(self, now: _dt.datetime | None = None) -> None:
        # ``now`` is injectable for tests; None means real wall-clock time.
        self._fixed_now = now

    def _now(self) -> _dt.datetime:
        return self._fixed_now or _dt.datetime.now()

    def can_handle(self, text: str) -> bool:
        return any(w in text for w in self._TIME_WORDS + self._DATE_WORDS)

    def handle(self, text: str) -> str:
        now = self._now()
        if any(w in text for w in self._DATE_WORDS):
            return f"Today is {now.strftime('%A, %B %d, %Y')}."
        return f"It is {now.strftime('%I:%M %p').lstrip('0')}."
