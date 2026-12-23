"""Session transcripts: every run is saved as JSONL for later audit.

A transcript records the task, each tool call with its arguments, and each
tool result (truncated). Secrets are redacted before anything is written.
"""
from __future__ import annotations

import json
import re
import time
from pathlib import Path

_SECRET_RX = re.compile(
    r"(sk-[0-9a-fA-F]{16,}|nvapi-[A-Za-z0-9_-]{16,}|gh[pousr]_[A-Za-z0-9]{20,}"
    r"|AKIA[0-9A-Z]{16}|Bearer\s+[A-Za-z0-9._-]{16,})"
)


def redact(text: str) -> str:
    return _SECRET_RX.sub("[REDACTED]", text)


class Transcript:
    def __init__(self, directory: str | Path, task: str):
        self.dir = Path(directory)
        self.dir.mkdir(parents=True, exist_ok=True)
        stamp = time.strftime("%Y%m%d-%H%M%S")
        self.path = self.dir / f"session-{stamp}.jsonl"
        self._write({"type": "task", "task": redact(task), "ts": time.time()})

    def _write(self, record: dict) -> None:
        with self.path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(record, ensure_ascii=False) + "\n")

    def tool_call(self, name: str, args: dict, result: str) -> None:
        self._write({
            "type": "tool", "name": name,
            "args": json.loads(redact(json.dumps(args))),
            "result": redact(result)[:4000],
            "ts": time.time(),
        })

    def final(self, text: str) -> None:
        self._write({"type": "final", "text": redact(text), "ts": time.time()})
