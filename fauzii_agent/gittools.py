"""Read-only git helpers: status, diff, and recent log.

Write operations (commit, push, reset) are deliberately absent. The agent
proposes changes; a human decides what gets committed.
"""
from __future__ import annotations

from .tools import Workspace


def status(ws: Workspace) -> str:
    return ws.run_command(["git", "status", "--short"])


def diff(ws: Workspace, staged: bool = False) -> str:
    argv = ["git", "diff"] + (["--staged"] if staged else [])
    return ws.run_command(argv)


def recent_log(ws: Workspace, count: int = 10) -> str:
    return ws.run_command(["git", "log", f"-{count}", "--oneline"])
