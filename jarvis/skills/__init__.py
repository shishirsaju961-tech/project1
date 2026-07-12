"""Built-in skills and the default skill lineup."""

from __future__ import annotations

from pathlib import Path

from jarvis.skills.base import Skill
from jarvis.skills.calculator import CalculatorSkill
from jarvis.skills.clock import ClockSkill
from jarvis.skills.notes import NotesSkill
from jarvis.skills.reminders import RemindersSkill
from jarvis.skills.smalltalk import SmallTalkSkill
from jarvis.skills.system_info import SystemInfoSkill

__all__ = [
    "Skill",
    "CalculatorSkill",
    "ClockSkill",
    "NotesSkill",
    "RemindersSkill",
    "SmallTalkSkill",
    "SystemInfoSkill",
    "default_skills",
]


def default_skills(data_dir: Path | str) -> list[Skill]:
    """The standard lineup, in dispatch order (first match wins)."""
    data_dir = Path(data_dir)
    return [
        NotesSkill(data_dir / "notes.json"),
        RemindersSkill(data_dir / "reminders.json"),
        ClockSkill(),
        CalculatorSkill(),
        SystemInfoSkill(),
        SmallTalkSkill(),
    ]
