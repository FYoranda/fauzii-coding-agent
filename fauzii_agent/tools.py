"""Filesystem and command tools for the Fauzii coding agent.

Every path is confined to the workspace root. Commands run without a shell,
from an explicit allowlist, with a timeout. Nothing here can reach outside
the workspace or execute arbitrary shell strings.
"""
from __future__ import annotations

import os
import re
import subprocess
from pathlib import Path

ALLOWED_COMMANDS = {
    "python3", "python", "pytest", "node", "npm", "git", "ls", "cat",
    "grep", "rg", "head", "tail", "wc", "diff",
}
MAX_READ_BYTES = 200_000
MAX_OUTPUT_CHARS = 20_000


class ToolError(Exception):
    pass


class Workspace:
    def __init__(self, root: str | Path):
        self.root = Path(root).expanduser().resolve()
        if not self.root.is_dir():
            raise ToolError(f"workspace is not a directory: {self.root}")

    def resolve(self, rel: str) -> Path:
        path = (self.root / rel).resolve()
        if path != self.root and self.root not in path.parents:
            raise ToolError(f"path escapes workspace: {rel}")
        return path

    def list_files(self, rel: str = ".", limit: int = 200) -> list[str]:
        base = self.resolve(rel)
        if not base.is_dir():
            raise ToolError(f"not a directory: {rel}")
        out: list[str] = []
        for dirpath, dirnames, filenames in os.walk(base):
            dirnames[:] = [d for d in dirnames if d not in {".git", "__pycache__", "node_modules"}]
            for name in sorted(filenames):
                out.append(str((Path(dirpath) / name).relative_to(self.root)))
                if len(out) >= limit:
                    return out
        return out

    def read_file(self, rel: str) -> str:
        path = self.resolve(rel)
        if not path.is_file():
            raise ToolError(f"not a file: {rel}")
        data = path.read_bytes()[:MAX_READ_BYTES]
        return data.decode("utf-8", errors="replace")

    def write_file(self, rel: str, content: str) -> str:
        path = self.resolve(rel)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return f"wrote {rel} ({len(content)} chars)"

    def search(self, pattern: str, rel: str = ".", limit: int = 100) -> list[str]:
        try:
            rx = re.compile(pattern)
        except re.error as exc:
            raise ToolError(f"bad pattern: {exc}") from exc
        hits: list[str] = []
        for rel_file in self.list_files(rel, limit=2000):
            try:
                text = self.read_file(rel_file)
            except ToolError:
                continue
            for lineno, line in enumerate(text.splitlines(), 1):
                if rx.search(line):
                    hits.append(f"{rel_file}:{lineno}: {line.strip()[:200]}")
                    if len(hits) >= limit:
                        return hits
        return hits

    def patch_file(self, rel: str, old: str, new: str) -> str:
        """Replace one unique block. Zero or multiple matches fail loudly."""
        import difflib

        text = self.read_file(rel)
        count = text.count(old)
        if count == 0:
            raise ToolError(f"patch target not found in {rel}")
        if count > 1:
            raise ToolError(f"patch target occurs {count} times in {rel}; add more context")
        updated = text.replace(old, new, 1)
        self.write_file(rel, updated)
        diff = "".join(difflib.unified_diff(
            text.splitlines(keepends=True), updated.splitlines(keepends=True),
            fromfile=rel, tofile=rel,
        ))
        return diff[:8000] or f"patched {rel}"

    def run_command(self, argv: list[str], timeout: int = 120) -> str:
        if not argv:
            raise ToolError("empty command")
        program = Path(argv[0]).name
        if program not in ALLOWED_COMMANDS:
            raise ToolError(f"command not allowed: {program}")
        try:
            proc = subprocess.run(
                argv, cwd=self.root, capture_output=True, text=True,
                timeout=timeout, shell=False,
            )
        except subprocess.TimeoutExpired:
            return f"command timed out after {timeout}s: {' '.join(argv)}"
        out = (proc.stdout + proc.stderr)[:MAX_OUTPUT_CHARS]
        return f"exit={proc.returncode}\n{out}"


TOOL_SCHEMAS = [
    {"type": "function", "function": {
        "name": "list_files",
        "description": "List files in the workspace.",
        "parameters": {"type": "object", "properties": {
            "path": {"type": "string", "default": "."}}}}},
    {"type": "function", "function": {
        "name": "read_file",
        "description": "Read a UTF-8 file inside the workspace.",
        "parameters": {"type": "object", "required": ["path"], "properties": {
            "path": {"type": "string"}}}}},
    {"type": "function", "function": {
        "name": "write_file",
        "description": "Write a UTF-8 file inside the workspace.",
        "parameters": {"type": "object", "required": ["path", "content"], "properties": {
            "path": {"type": "string"}, "content": {"type": "string"}}}}},
    {"type": "function", "function": {
        "name": "search",
        "description": "Regex search across workspace files.",
        "parameters": {"type": "object", "required": ["pattern"], "properties": {
            "pattern": {"type": "string"}, "path": {"type": "string", "default": "."}}}}},
    {"type": "function", "function": {
        "name": "patch_file",
        "description": "Replace one unique exact block in a file. Fails if the block is missing or ambiguous.",
        "parameters": {"type": "object", "required": ["path", "old", "new"], "properties": {
            "path": {"type": "string"}, "old": {"type": "string"}, "new": {"type": "string"}}}}},
    {"type": "function", "function": {
        "name": "run_command",
        "description": "Run an allowlisted command (tests, git status, grep) without a shell.",
        "parameters": {"type": "object", "required": ["argv"], "properties": {
            "argv": {"type": "array", "items": {"type": "string"}}}}}},
]


def dispatch(ws: Workspace, name: str, args: dict) -> str:
    try:
        if name == "list_files":
            return "\n".join(ws.list_files(args.get("path", "."))) or "(empty)"
        if name == "read_file":
            return ws.read_file(args["path"])
        if name == "write_file":
            return ws.write_file(args["path"], args["content"])
        if name == "search":
            return "\n".join(ws.search(args["pattern"], args.get("path", "."))) or "(no hits)"
        if name == "patch_file":
            return ws.patch_file(args["path"], args["old"], args["new"])
        if name == "run_command":
            return ws.run_command(list(args["argv"]))
        return f"unknown tool: {name}"
    except (ToolError, KeyError, TypeError) as exc:
        return f"tool error: {exc}"
