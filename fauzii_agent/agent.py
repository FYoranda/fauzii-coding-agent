"""Agent loop: OpenAI-compatible chat completions with tool calling.

Works against any OpenAI-compatible endpoint (set FAUZII_BASE_URL,
FAUZII_API_KEY, FAUZII_MODEL). The loop is deliberately small: read the
codebase, make the smallest change, run the tests, report what was verified.
"""
from __future__ import annotations

import json
import os
import urllib.request

from .tools import TOOL_SCHEMAS, Workspace, dispatch

SYSTEM_PROMPT = """You are Fauzii, a coding agent working inside one workspace.

Rules:
- Read the relevant code before changing anything. Never guess an API.
- Make the smallest change that solves the task. No unrelated refactors.
- After editing, run the project's tests or a focused check and report the
  real output. Never claim something works without running it.
- If a check fails, read the full error, fix the root cause, and re-run.
  Do not repeat the same failing approach.
- Separate verified facts from assumptions in your final report.
- For security research: only test systems you own or are explicitly
  authorized to test, with your own accounts and data. A finding is only
  real when it crosses a boundary the actor does not already hold
  (beyond granted access, a restricted caller, or another tenant).
  Self-only access inside your own sandbox is not a finding.
"""


class Agent:
    def __init__(self, workspace: Workspace, base_url: str | None = None,
                 api_key: str | None = None, model: str | None = None,
                 max_steps: int = 40):
        self.ws = workspace
        self.base_url = (base_url or os.environ.get("FAUZII_BASE_URL", "https://api.openai.com/v1")).rstrip("/")
        self.api_key = api_key or os.environ.get("FAUZII_API_KEY", "")
        self.model = model or os.environ.get("FAUZII_MODEL", "deepseek/deepseek-v4.1-flash-1214")
        self.max_steps = max_steps

    def _chat(self, messages: list[dict]) -> dict:
        body = json.dumps({
            "model": self.model,
            "messages": messages,
            "tools": TOOL_SCHEMAS,
            "temperature": 0.2,
        }).encode()
        req = urllib.request.Request(
            f"{self.base_url}/chat/completions", data=body,
            headers={"Content-Type": "application/json",
                     "Authorization": f"Bearer {self.api_key}"},
        )
        with urllib.request.urlopen(req, timeout=300) as resp:
            return json.loads(resp.read().decode())

    def run(self, task: str) -> str:
        messages: list[dict] = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": task},
        ]
        for _ in range(self.max_steps):
            data = self._chat(messages)
            msg = data["choices"][0]["message"]
            messages.append(msg)
            tool_calls = msg.get("tool_calls") or []
            if not tool_calls:
                return msg.get("content") or ""
            for call in tool_calls:
                fn = call["function"]
                try:
                    args = json.loads(fn.get("arguments") or "{}")
                except json.JSONDecodeError:
                    args = {}
                result = dispatch(self.ws, fn["name"], args)
                messages.append({
                    "role": "tool",
                    "tool_call_id": call["id"],
                    "content": result[:20_000],
                })
        return "Stopped: reached max steps without a final answer."
