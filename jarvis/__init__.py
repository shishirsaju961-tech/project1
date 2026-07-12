"""Jarvis — a modular personal assistant.

Core pieces:
- ``jarvis.assistant.Assistant``: routes user input to the first skill that
  can handle it, with an optional LLM fallback for open-ended conversation.
- ``jarvis.skills``: built-in skills (time, math, notes, reminders, ...).
- ``jarvis.cli``: interactive REPL, also usable one-shot (``jarvis "2+2"``).
"""

__version__ = "0.1.0"

from jarvis.assistant import Assistant

__all__ = ["Assistant", "__version__"]
