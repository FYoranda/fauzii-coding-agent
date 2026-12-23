"""Context compaction for long sessions.

When the history grows past a character budget, older tool results are
truncated first (they are the bulkiest and least needed verbatim), then
oldest turns are dropped. The system prompt and the latest turns always
survive.
"""
from __future__ import annotations


def _size(messages: list[dict]) -> int:
    return sum(len(str(m.get("content") or "")) for m in messages)


def compact(messages: list[dict], budget_chars: int = 120_000,
            keep_last: int = 12) -> list[dict]:
    if _size(messages) <= budget_chars:
        return messages
    head = messages[:1]  # system prompt
    tail = messages[-keep_last:]
    middle = messages[1:-keep_last] if len(messages) > keep_last + 1 else []
    shrunk: list[dict] = []
    for msg in middle:
        msg = dict(msg)
        content = str(msg.get("content") or "")
        if msg.get("role") == "tool" and len(content) > 500:
            msg["content"] = content[:500] + "\n[truncated by compaction]"
        shrunk.append(msg)
    result = head + shrunk + tail
    while _size(result) > budget_chars and len(result) > keep_last + 1:
        result.pop(1)
    return result
