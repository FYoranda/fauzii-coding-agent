"""Offline demo: run the agent loop against a scripted fake client.

No API key needed. Shows the real tool dispatch path: the fake model asks
to write a file and run a command, the workspace tools execute both, and
the agent reports the verified result.

    python3 examples/demo.py
"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from fauzii_agent.agent import Agent
from fauzii_agent.config import Config
from fauzii_agent.tools import Workspace


class ScriptedClient:
    def __init__(self):
        self.step = 0

    def chat(self, messages, tools=None):
        self.step += 1
        if self.step == 1:
            return {"choices": [{"message": {"role": "assistant", "content": None,
                    "tool_calls": [{"id": "1", "function": {"name": "write_file",
                    "arguments": json.dumps({"path": "hello.py",
                    "content": "print('hello from fauzii')\n"})}}]}}]}
        if self.step == 2:
            return {"choices": [{"message": {"role": "assistant", "content": None,
                    "tool_calls": [{"id": "2", "function": {"name": "run_command",
                    "arguments": json.dumps({"argv": ["python3", "hello.py"]})}}]}}]}
        return {"choices": [{"message": {"role": "assistant",
                "content": "Verified: wrote hello.py and ran it, output was "
                           "'hello from fauzii' with exit=0."}}]}


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        agent = Agent(Workspace(tmp), config=Config(api_key="demo"),
                      client=ScriptedClient(), transcript_dir=Path(tmp) / "transcripts")
        print(agent.run("write hello.py and run it"))
        transcript = next((Path(tmp) / "transcripts").glob("*.jsonl"))
        print(f"\nTranscript records: {len(transcript.read_text().splitlines())}")


if __name__ == "__main__":
    main()
