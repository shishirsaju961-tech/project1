"""Note-taking skill with JSON persistence."""

from __future__ import annotations

import json
import time
from pathlib import Path

from jarvis.skills.base import Skill


class NotesSkill(Skill):
    name = "notes"
    description = "Save and list notes ('note buy milk', 'show my notes', 'clear notes')."

    def __init__(self, storage_path: Path | str) -> None:
        self._path = Path(storage_path)

    def _load(self) -> list[dict]:
        if not self._path.exists():
            return []
        try:
            return json.loads(self._path.read_text())
        except (json.JSONDecodeError, OSError):
            return []

    def _save(self, notes: list[dict]) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._path.write_text(json.dumps(notes, indent=2))

    def can_handle(self, text: str) -> bool:
        stripped = text.strip()
        return (
            stripped.startswith(("note ", "take a note", "remember that "))
            or stripped in ("show my notes", "show notes", "list notes", "my notes")
            or stripped in ("clear notes", "delete notes", "delete all notes")
        )

    def handle(self, text: str) -> str:
        stripped = text.strip()
        if stripped in ("clear notes", "delete notes", "delete all notes"):
            self._save([])
            return "All notes cleared."
        if stripped in ("show my notes", "show notes", "list notes", "my notes"):
            notes = self._load()
            if not notes:
                return "You have no notes."
            lines = [f"{i}. {n['text']}" for i, n in enumerate(notes, start=1)]
            return "Your notes:\n" + "\n".join(lines)

        for prefix in ("take a note", "remember that", "note"):
            if stripped.startswith(prefix):
                body = stripped[len(prefix):].strip(" :,-")
                break
        else:  # pragma: no cover - can_handle guarantees a prefix
            body = stripped
        if not body:
            return "What should the note say? Try: note buy milk"
        notes = self._load()
        notes.append({"text": body, "created_at": time.time()})
        self._save(notes)
        return f"Noted: {body}"
