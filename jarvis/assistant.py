"""The assistant core: dispatches input to skills, with optional LLM fallback."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Callable

from jarvis.skills import default_skills
from jarvis.skills.base import Skill
from jarvis.skills.reminders import RemindersSkill

DEFAULT_DATA_DIR = Path(os.environ.get("JARVIS_DATA_DIR", "~/.jarvis")).expanduser()

_FALLBACK_REPLY = (
    "I don't know how to help with that yet. Say 'help' to see what I can do."
)


class HelpSkill(Skill):
    """Lists every registered skill. Built here because it needs the roster."""

    name = "help"
    description = "Show this help."

    def __init__(self, roster: list[Skill]) -> None:
        self._roster = roster

    def can_handle(self, text: str) -> bool:
        return text.strip().rstrip("!.?") in ("help", "what can you do", "commands")

    def handle(self, text: str) -> str:
        lines = ["Here's what I can do:"]
        for skill in self._roster:
            lines.append(f"- {skill.name}: {skill.description}")
        lines.append("- help: Show this help.")
        lines.append("Say 'exit' or 'quit' to leave.")
        return "\n".join(lines)


class Assistant:
    """Routes each utterance to the first skill that claims it.

    ``fallback`` is called with the raw text when no skill matches — wire in
    ``jarvis.llm.ClaudeFallback.ask`` for open-ended conversation.
    """

    def __init__(
        self,
        skills: list[Skill] | None = None,
        data_dir: Path | str = DEFAULT_DATA_DIR,
        fallback: Callable[[str], str] | None = None,
    ) -> None:
        self.skills = skills if skills is not None else default_skills(data_dir)
        self.skills.append(HelpSkill(self.skills[:]))
        self._fallback = fallback

    def _due_reminders(self) -> list[str]:
        due: list[str] = []
        for skill in self.skills:
            if isinstance(skill, RemindersSkill):
                due.extend(skill.pop_due())
        return due

    def respond(self, text: str) -> str:
        """Answer one utterance; due reminders are prepended to the reply."""
        normalized = text.strip().lower()
        preamble = "".join(f"⏰ Reminder: {task}\n" for task in self._due_reminders())
        if not normalized:
            return (preamble + "Say something — or 'help' to see what I can do.").strip()
        for skill in self.skills:
            if skill.can_handle(normalized):
                return (preamble + skill.handle(normalized)).strip()
        if self._fallback is not None:
            try:
                return (preamble + self._fallback(text.strip())).strip()
            except Exception as exc:  # LLM errors shouldn't crash the REPL
                return (preamble + f"(LLM fallback failed: {exc}) " + _FALLBACK_REPLY).strip()
        return (preamble + _FALLBACK_REPLY).strip()
