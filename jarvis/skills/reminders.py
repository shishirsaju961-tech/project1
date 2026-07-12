"""Reminder skill: schedule reminders and surface the ones that are due."""

from __future__ import annotations

import json
import re
import time
from pathlib import Path

from jarvis.skills.base import Skill

_IN_RE = re.compile(
    r"remind me (?:to |about )?(?P<task>.+?) in (?P<amount>\d+) (?P<unit>second|minute|hour|day)s?\s*$"
)
_UNIT_SECONDS = {"second": 1, "minute": 60, "hour": 3600, "day": 86400}


class RemindersSkill(Skill):
    name = "reminders"
    description = (
        "Set reminders ('remind me to stretch in 20 minutes', 'show reminders'). "
        "Due reminders are announced on your next interaction."
    )

    def __init__(self, storage_path: Path | str, clock=time.time) -> None:
        self._path = Path(storage_path)
        self._clock = clock  # injectable for tests

    def _load(self) -> list[dict]:
        if not self._path.exists():
            return []
        try:
            return json.loads(self._path.read_text())
        except (json.JSONDecodeError, OSError):
            return []

    def _save(self, reminders: list[dict]) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._path.write_text(json.dumps(reminders, indent=2))

    def pop_due(self) -> list[str]:
        """Return tasks whose time has arrived, removing them from storage."""
        now = self._clock()
        reminders = self._load()
        due = [r["task"] for r in reminders if r["due_at"] <= now]
        if due:
            self._save([r for r in reminders if r["due_at"] > now])
        return due

    def can_handle(self, text: str) -> bool:
        stripped = text.strip()
        return bool(_IN_RE.match(stripped)) or stripped in (
            "show reminders",
            "list reminders",
            "my reminders",
        )

    def handle(self, text: str) -> str:
        stripped = text.strip()
        if stripped in ("show reminders", "list reminders", "my reminders"):
            reminders = sorted(self._load(), key=lambda r: r["due_at"])
            if not reminders:
                return "You have no pending reminders."
            now = self._clock()
            lines = []
            for r in reminders:
                minutes = max(0, int((r["due_at"] - now) // 60))
                lines.append(f"- {r['task']} (in about {minutes} min)")
            return "Pending reminders:\n" + "\n".join(lines)

        match = _IN_RE.match(stripped)
        assert match is not None
        seconds = int(match["amount"]) * _UNIT_SECONDS[match["unit"]]
        reminders = self._load()
        reminders.append({"task": match["task"], "due_at": self._clock() + seconds})
        self._save(reminders)
        return f"Reminder set: {match['task']} in {match['amount']} {match['unit']}{'s' if match['amount'] != '1' else ''}."
