"""Exact-match patching lives on Workspace.patch_file; this is a thin alias."""
from __future__ import annotations

from .tools import Workspace


def apply_patch(ws: Workspace, rel: str, old: str, new: str) -> str:
    return ws.patch_file(rel, old, new)
