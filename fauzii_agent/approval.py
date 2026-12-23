"""Per-tool approval gate.

Read-only tools run automatically. Write and command tools can require a
human yes first. The approver is a callable so the CLI can prompt on stdin
while tests inject a scripted answer.
"""
from __future__ import annotations

READ_ONLY_TOOLS = {"list_files", "read_file", "search"}
GATED_TOOLS = {"write_file", "patch_file", "run_command"}


class ApprovalGate:
    def __init__(self, approver=None, enabled: bool = False):
        self.enabled = enabled
        self.approver = approver or self._prompt

    @staticmethod
    def _prompt(name: str, args: dict) -> bool:
        answer = input(f"Allow {name} {args}? [y/N] ").strip().lower()
        return answer in {"y", "yes"}

    def check(self, name: str, args: dict) -> bool:
        if not self.enabled or name in READ_ONLY_TOOLS:
            return True
        if name in GATED_TOOLS:
            return bool(self.approver(name, args))
        return True
