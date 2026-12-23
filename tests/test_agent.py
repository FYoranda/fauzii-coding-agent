import json
import tempfile
import unittest
from pathlib import Path

from fauzii_agent.agent import Agent
from fauzii_agent.config import Config
from fauzii_agent.session import Transcript, redact
from fauzii_agent.tools import ToolError, Workspace


class FakeClient:
    """Returns a scripted tool call, then a final answer."""

    def __init__(self):
        self.calls = 0

    def chat(self, messages, tools=None):
        self.calls += 1
        if self.calls == 1:
            return {"choices": [{"message": {
                "role": "assistant", "content": None,
                "tool_calls": [{"id": "1", "function": {
                    "name": "write_file",
                    "arguments": json.dumps({"path": "hello.txt", "content": "hi\n"})}}],
            }}]}
        return {"choices": [{"message": {"role": "assistant", "content": "done: wrote hello.txt"}}]}


class AgentTest(unittest.TestCase):
    def test_agent_loop_executes_tools(self):
        with tempfile.TemporaryDirectory() as tmp:
            agent = Agent(Workspace(tmp), config=Config(api_key="test"), client=FakeClient())
            self.assertEqual(agent.run("write hello"), "done: wrote hello.txt")
            self.assertEqual(Path(tmp, "hello.txt").read_text(), "hi\n")

    def test_patch_unique_block(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = Workspace(tmp)
            ws.write_file("a.py", "x = 1\ny = 2\n")
            diff = ws.patch_file("a.py", "x = 1", "x = 10")
            self.assertIn("-x = 1", diff)
            self.assertIn("+x = 10", diff)
            with self.assertRaises(ToolError):
                ws.patch_file("a.py", "missing", "nope")
            ws.write_file("b.py", "same\nsame\n")
            with self.assertRaises(ToolError):
                ws.patch_file("b.py", "same", "other")

    def test_config_redacts_key(self):
        cfg = Config(api_key="sk-secretvalue123456")
        self.assertEqual(cfg.redacted()["api_key"], "***")
        self.assertNotIn("secretvalue", json.dumps(cfg.redacted()))

    def test_transcript_redacts_secrets(self):
        with tempfile.TemporaryDirectory() as tmp:
            fake_sk = "sk-" + "0123456789abcdef" * 2
            fake_nv = "nvapi-" + "abcdefghijklmnop1234"
            t = Transcript(tmp, f"use key {fake_sk}")
            t.tool_call("read_file", {"path": "a"}, f"token {fake_nv}")
            t.final("ok")
            text = t.path.read_text()
            self.assertNotIn(fake_sk, text)
            self.assertNotIn(fake_nv, text)
            self.assertIn("[REDACTED]", text)

    def test_redact_plain_text_unchanged(self):
        self.assertEqual(redact("nothing secret here"), "nothing secret here")


if __name__ == "__main__":
    unittest.main()
