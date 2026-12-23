"""Streaming chat completions (Server-Sent Events).

Parses the OpenAI-compatible SSE stream: `data: {...}` lines ending with
`data: [DONE]`. Yields text deltas as they arrive and assembles tool calls
from their streamed fragments.
"""
from __future__ import annotations

import json
import urllib.request
from collections.abc import Iterator

from .config import Config


def parse_sse(lines) -> Iterator[dict]:
    for raw in lines:
        line = raw.decode("utf-8", errors="replace").strip() if isinstance(raw, bytes) else raw.strip()
        if not line.startswith("data:"):
            continue
        payload = line[5:].strip()
        if payload == "[DONE]":
            return
        try:
            yield json.loads(payload)
        except json.JSONDecodeError:
            continue


def assemble(chunks) -> tuple[str, list[dict]]:
    """Collect streamed text and tool calls into a final message shape."""
    text_parts: list[str] = []
    tool_calls: dict[int, dict] = {}
    for chunk in chunks:
        choices = chunk.get("choices") or []
        if not choices:
            continue
        delta = choices[0].get("delta") or {}
        if delta.get("content"):
            text_parts.append(delta["content"])
        for call in delta.get("tool_calls") or []:
            index = call.get("index", 0)
            entry = tool_calls.setdefault(index, {"id": "", "function": {"name": "", "arguments": ""}})
            if call.get("id"):
                entry["id"] = call["id"]
            fn = call.get("function") or {}
            if fn.get("name"):
                entry["function"]["name"] += fn["name"]
            if fn.get("arguments"):
                entry["function"]["arguments"] += fn["arguments"]
    return "".join(text_parts), [tool_calls[i] for i in sorted(tool_calls)]


class StreamingClient:
    def __init__(self, config: Config):
        self.config = config

    def stream(self, messages: list[dict], tools: list[dict] | None = None,
               on_text=None) -> dict:
        payload: dict = {"model": self.config.model, "messages": messages,
                         "temperature": self.config.temperature, "stream": True}
        if tools:
            payload["tools"] = tools
        req = urllib.request.Request(
            f"{self.config.base_url}/chat/completions",
            data=json.dumps(payload).encode(),
            headers={"Content-Type": "application/json",
                     "Authorization": f"Bearer {self.config.api_key}",
                     **self.config.extra_headers},
        )
        with urllib.request.urlopen(req, timeout=self.config.request_timeout) as resp:
            chunks = []
            for chunk in parse_sse(resp):
                chunks.append(chunk)
                if on_text:
                    delta = (chunk.get("choices") or [{}])[0].get("delta") or {}
                    if delta.get("content"):
                        on_text(delta["content"])
        text, tool_calls = assemble(chunks)
        message: dict = {"role": "assistant", "content": text or None}
        if tool_calls:
            message["tool_calls"] = tool_calls
        return {"choices": [{"message": message}]}
