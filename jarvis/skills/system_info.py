"""System information skill (platform, CPU, memory, uptime)."""

from __future__ import annotations

import os
import platform

from jarvis.skills.base import Skill


def _memory_summary() -> str | None:
    """Best-effort memory line from /proc/meminfo (Linux only)."""
    try:
        info = {}
        with open("/proc/meminfo") as fh:
            for line in fh:
                key, _, rest = line.partition(":")
                info[key] = rest.strip()
        total = int(info["MemTotal"].split()[0]) // 1024
        available = int(info["MemAvailable"].split()[0]) // 1024
        return f"Memory: {available} MB available of {total} MB"
    except (OSError, KeyError, ValueError, IndexError):
        return None


class SystemInfoSkill(Skill):
    name = "system"
    description = "Report on the machine ('system info', 'how much memory', 'what os')."

    _TRIGGERS = (
        "system info",
        "system status",
        "how much memory",
        "memory usage",
        "what os",
        "which os",
        "cpu info",
        "how many cpus",
        "how many cores",
    )

    def can_handle(self, text: str) -> bool:
        return any(t in text for t in self._TRIGGERS)

    def handle(self, text: str) -> str:
        lines = [
            f"OS: {platform.system()} {platform.release()} ({platform.machine()})",
            f"Python: {platform.python_version()}",
            f"CPUs: {os.cpu_count()}",
        ]
        memory = _memory_summary()
        if memory:
            lines.append(memory)
        return "\n".join(lines)
