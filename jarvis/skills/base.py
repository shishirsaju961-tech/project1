"""Skill interface used by the assistant's dispatcher."""

from __future__ import annotations

from abc import ABC, abstractmethod


class Skill(ABC):
    """A unit of capability: decides whether it applies, then answers.

    ``can_handle`` must be cheap and side-effect free — the dispatcher calls
    it on every skill for every utterance. ``handle`` is only called on the
    skill that claimed the input.
    """

    #: Short human-readable name, shown by the "help" skill.
    name: str = "skill"
    #: One-line description of what the skill does, shown by "help".
    description: str = ""

    @abstractmethod
    def can_handle(self, text: str) -> bool:
        """Return True if this skill should answer ``text`` (lowercased)."""

    @abstractmethod
    def handle(self, text: str) -> str:
        """Produce a reply for ``text``. Called only after can_handle."""
