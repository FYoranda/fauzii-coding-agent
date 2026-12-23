"""Agent loop: OpenAI-compatible chat completions with tool calling.

Works against any OpenAI-compatible endpoint (set FAUZII_BASE_URL,
FAUZII_API_KEY, FAUZII_MODEL). The loop is deliberately small: read the
codebase, make the smallest change, run the tests, report what was verified.
"""
from __future__ import annotations

import json
from pathlib import Path

from .client import ChatClient
from .config import Config
from .session import Transcript
from .tools import TOOL_SCHEMAS, Workspace, dispatch

SYSTEM_PROMPT = """You are Fauzii, a coding agent working inside one workspace.

Rules:
- Read the relevant code before changing anything. Never guess an API.
- Make the smallest change that solves the task. No unrelated refactors.
- Prefer patch_file with a unique exact block over rewriting whole files.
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
    def __init__(self, workspace: Workspace, config: Config | None = None,
                 client=None, transcript_dir: str | Path | None = None,
                 skills: list | None = None, approval=None,
                 history: list[dict] | None = None, **overrides):
        self.ws = workspace
        self.config = config or Config.load(**overrides)
        self.client = client or ChatClient(self.config)
        self.transcript_dir = transcript_dir
        self.skills = skills or []
        self.approval = approval
        self.history = history or []

    def run(self, task: str) -> str:
        transcript = Transcript(self.transcript_dir, task) if self.transcript_dir else None
        from .skills import skills_prompt

        messages: list[dict] = [
            {"role": "system", "content": SYSTEM_PROMPT + skills_prompt(self.skills)},
            *self.history,
            {"role": "user", "content": task},
        ]
        from .compaction import compact

        for _ in range(self.config.max_steps):
            messages = compact(messages)
            if hasattr(self.client, "stream"):
                data = self.client.stream(messages, tools=TOOL_SCHEMAS)
            else:
                data = self.client.chat(messages, tools=TOOL_SCHEMAS)
            msg = data["choices"][0]["message"]
            messages.append(msg)
            tool_calls = msg.get("tool_calls") or []
            if not tool_calls:
                final = msg.get("content") or ""
                if transcript:
                    transcript.final(final)
                return final
            for call in tool_calls:
                fn = call["function"]
                try:
                    args = json.loads(fn.get("arguments") or "{}")
                except json.JSONDecodeError:
                    args = {}
                if self.approval is not None and not self.approval.check(fn["name"], args):
                    result = f"denied by approval gate: {fn['name']} was not run"
                else:
                    result = dispatch(self.ws, fn["name"], args)
                if transcript:
                    transcript.tool_call(fn["name"], args, result)
                messages.append({
                    "role": "tool",
                    "tool_call_id": call["id"],
                    "content": result[:20_000],
                })
        return "Stopped: reached max steps without a final answer."
