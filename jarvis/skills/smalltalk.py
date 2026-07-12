"""Greetings, identity, jokes, and other small talk."""

from __future__ import annotations

import random

from jarvis.skills.base import Skill

_JOKES = [
    "Why do programmers prefer dark mode? Because light attracts bugs.",
    "There are only two hard things in computer science: cache invalidation, naming things, and off-by-one errors.",
    "I would tell you a UDP joke, but you might not get it.",
    "A SQL query walks into a bar, goes up to two tables and asks: may I join you?",
    "Why did the developer go broke? Because they used up all their cache.",
]


class SmallTalkSkill(Skill):
    name = "smalltalk"
    description = "Greetings, 'who are you', jokes, thanks."

    def __init__(self, rng: random.Random | None = None) -> None:
        self._rng = rng or random.Random()

    def can_handle(self, text: str) -> bool:
        stripped = text.strip().rstrip("!.?").strip()
        return (
            stripped in ("hello", "hi", "hey", "good morning", "good afternoon", "good evening")
            or "who are you" in stripped
            or "your name" in stripped
            or "tell me a joke" in stripped
            or stripped in ("joke", "another joke", "thanks", "thank you")
            or "how are you" in stripped
        )

    def handle(self, text: str) -> str:
        stripped = text.strip().rstrip("!.?").strip()
        if "joke" in stripped:
            return self._rng.choice(_JOKES)
        if "who are you" in stripped or "your name" in stripped:
            return "I'm Jarvis, your personal assistant. Ask me for 'help' to see what I can do."
        if "how are you" in stripped:
            return "Running at full capacity. How can I help?"
        if stripped in ("thanks", "thank you"):
            return "Anytime."
        return "Hello! How can I help? (Try 'help' to see what I can do.)"
