"""A tiny task list the agent and user can both read.

Stored as markdown checkboxes in the workspace (.fauzii/todo.md) so it
survives sessions and shows up in git diff like any other file.
"""
from __future__ import annotations

from pathlib import Path

from .tools import Workspace


class TodoList:
    def __init__(self, ws: Workspace, rel: str = ".fauzii/todo.md"):
        self.ws = ws
        self.rel = rel

    def _read(self) -> list[tuple[bool, str]]:
        try:
            text = self.ws.read_file(self.rel)
        except Exception:
            return []
        items = []
        for line in text.splitlines():
            line = line.strip()
            if line.startswith("- [x] "):
                items.append((True, line[6:]))
            elif line.startswith("- [ ] "):
                items.append((False, line[6:]))
        return items

    def _write(self, items: list[tuple[bool, str]]) -> None:
        body = "# Todo\n\n" + "\n".join(
            f"- [{'x' if done else ' '}] {text}" for done, text in items
        ) + "\n"
        self.ws.write_file(self.rel, body)

    def add(self, text: str) -> None:
        items = self._read()
        items.append((False, text))
        self._write(items)

    def complete(self, index: int) -> None:
        items = self._read()
        done, text = items[index]
        items[index] = (True, text)
        self._write(items)

    def render(self) -> str:
        items = self._read()
        if not items:
            return "(no tasks)"
        return "\n".join(
            f"{i}. [{'x' if done else ' '}] {text}" for i, (done, text) in enumerate(items)
        )
