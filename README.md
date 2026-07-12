# Jarvis

A modular personal assistant for your terminal. Works fully offline out of the
box, and gets a Claude-powered brain for open-ended questions when an API key
is available.

## Quick start

No installation needed — the core has zero dependencies:

```bash
python -m jarvis                 # interactive mode
python -m jarvis what is 2 + 2   # one-shot query
```

Or install it to get the `jarvis` command:

```bash
pip install .            # core
pip install ".[llm]"     # + Claude fallback for open-ended questions
```

## What it can do

| Say | Skill |
| --- | --- |
| `what time is it` / `what's today's date` | clock |
| `what is 12 * (3 + 4)` / `2^10` | calculator (safe AST evaluator, no `eval`) |
| `note buy milk` / `show my notes` / `clear notes` | notes (persisted to disk) |
| `remind me to stretch in 20 minutes` / `show reminders` | reminders (announced when due) |
| `system info` / `how much memory` | system report |
| `hello` / `tell me a joke` / `who are you` | small talk |
| `help` | list all skills |

Anything no skill claims goes to the Claude fallback — if the `anthropic`
package is installed and `ANTHROPIC_API_KEY` is set. Otherwise Jarvis says it
doesn't know. Disable the fallback with `--no-llm`.

Notes and reminders are stored as JSON under `~/.jarvis` (override with
`--data-dir` or the `JARVIS_DATA_DIR` environment variable).

## Adding a skill

Subclass `jarvis.skills.base.Skill`, implement `can_handle(text)` and
`handle(text)`, and add it to the lineup in `jarvis/skills/__init__.py`
(dispatch order matters — first match wins):

```python
from jarvis.skills.base import Skill

class WeatherSkill(Skill):
    name = "weather"
    description = "Report the weather ('what's the weather')."

    def can_handle(self, text: str) -> bool:
        return "weather" in text

    def handle(self, text: str) -> str:
        return "Sunny, probably."
```

## Development

```bash
python -m unittest discover -s tests -v
```

The test suite uses only the standard library.
