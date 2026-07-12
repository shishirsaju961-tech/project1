"""Command-line interface: interactive REPL or one-shot query."""

from __future__ import annotations

import argparse
import sys

from jarvis import __version__
from jarvis.assistant import DEFAULT_DATA_DIR, Assistant
from jarvis.llm import ClaudeFallback

_BANNER = f"""\
Jarvis v{__version__} — your personal assistant.
Type 'help' for commands, 'exit' to quit."""


def build_assistant(data_dir=DEFAULT_DATA_DIR, use_llm: bool = True) -> Assistant:
    fallback = None
    if use_llm and ClaudeFallback.available():
        fallback = ClaudeFallback().ask
    return Assistant(data_dir=data_dir, fallback=fallback)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="jarvis", description="Jarvis personal assistant"
    )
    parser.add_argument(
        "query", nargs="*", help="one-shot query; omit for interactive mode"
    )
    parser.add_argument(
        "--data-dir", default=DEFAULT_DATA_DIR, help="where notes/reminders are stored"
    )
    parser.add_argument(
        "--no-llm", action="store_true", help="disable the Claude fallback"
    )
    parser.add_argument("--version", action="version", version=f"jarvis {__version__}")
    args = parser.parse_args(argv)

    assistant = build_assistant(data_dir=args.data_dir, use_llm=not args.no_llm)

    if args.query:
        print(assistant.respond(" ".join(args.query)))
        return 0

    print(_BANNER)
    while True:
        try:
            line = input("you> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if line.lower() in ("exit", "quit", "bye", "goodbye"):
            print("jarvis> Goodbye.")
            break
        print(f"jarvis> {assistant.respond(line)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
