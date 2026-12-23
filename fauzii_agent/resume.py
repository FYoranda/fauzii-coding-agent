"""Resume a run from its saved transcript.

Rebuilds the message history from the redacted JSONL transcript: the
original task, each tool call, and each tool result. The agent then
continues with a follow-up task in that context.
"""
from __future__ import annotations

import json
from pathlib import Path


def load_transcript(path: str | Path) -> list[dict]:
    records = [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]
    messages: list[dict] = []
    for record in records:
        if record["type"] == "task":
            messages.append({"role": "user", "content": record["task"]})
        elif record["type"] == "tool":
            call_id = f"resume-{len(messages)}"
            messages.append({"role": "assistant", "content": None, "tool_calls": [{
                "id": call_id,
                "function": {"name": record["name"],
                             "arguments": json.dumps(record["args"])},
            }]})
            messages.append({"role": "tool", "tool_call_id": call_id,
                             "content": record["result"]})
        elif record["type"] == "final":
            messages.append({"role": "assistant", "content": record["text"]})
    return messages
