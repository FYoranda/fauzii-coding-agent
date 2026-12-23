import json
import tempfile
import unittest
from pathlib import Path

from fauzii_agent.agent import Agent
from fauzii_agent.approval import ApprovalGate
from fauzii_agent.compaction import compact
from fauzii_agent.config import Config
from fauzii_agent.resume import load_transcript
from fauzii_agent.session import Transcript
from fauzii_agent.streaming import assemble, parse_sse
from fauzii_agent.tools import Workspace


class StreamingTest(unittest.TestCase):
    def test_parse_and_assemble(self):
        lines = [
            'data: {"choices":[{"delta":{"content":"hel"}}]}',
            'data: {"choices":[{"delta":{"content":"lo"}}]}',
            'data: {"choices":[{"delta":{"tool_calls":[{"index":0,"id":"1",'
            '"function":{"name":"read_","arguments":"{\\"path\\":"}}]}}]}',
            'data: {"choices":[{"delta":{"tool_calls":[{"index":0,'
            '"function":{"name":"file","arguments":"\\"a.py\\"}"}}]}}]}',
            "data: [DONE]",
        ]
        text, calls = assemble(parse_sse(lines))
        self.assertEqual(text, "hello")
        self.assertEqual(calls[0]["function"]["name"], "read_file")
        self.assertEqual(json.loads(calls[0]["function"]["arguments"]), {"path": "a.py"})


class ApprovalTest(unittest.TestCase):
    def test_gate_blocks_denied_write(self):
        gate = ApprovalGate(approver=lambda name, args: False, enabled=True)
        self.assertTrue(gate.check("read_file", {"path": "a"}))
        self.assertFalse(gate.check("write_file", {"path": "a", "content": "x"}))

    def test_agent_respects_denial(self):
        class Client:
            def __init__(self):
                self.calls = 0

            def chat(self, messages, tools=None):
                self.calls += 1
                if self.calls == 1:
                    return {"choices": [{"message": {"role": "assistant", "content": None,
                            "tool_calls": [{"id": "1", "function": {"name": "write_file",
                            "arguments": json.dumps({"path": "x.txt", "content": "x"})}}]}}]}
                tool_msg = [m for m in messages if m.get("role") == "tool"][0]
                return {"choices": [{"message": {"role": "assistant",
                        "content": tool_msg["content"]}}]}

        with tempfile.TemporaryDirectory() as tmp:
            gate = ApprovalGate(approver=lambda name, args: False, enabled=True)
            agent = Agent(Workspace(tmp), config=Config(api_key="t"),
                          client=Client(), approval=gate)
            result = agent.run("write x")
            self.assertIn("denied by approval gate", result)
            self.assertFalse(Path(tmp, "x.txt").exists())


class ResumeTest(unittest.TestCase):
    def test_transcript_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Transcript(tmp, "fix the bug")
            t.tool_call("read_file", {"path": "a.py"}, "contents")
            t.final("done")
            messages = load_transcript(t.path)
            self.assertEqual(messages[0], {"role": "user", "content": "fix the bug"})
            self.assertEqual(messages[1]["tool_calls"][0]["function"]["name"], "read_file")
            self.assertEqual(messages[2]["content"], "contents")
            self.assertEqual(messages[3]["content"], "done")


class CompactionTest(unittest.TestCase):
    def test_compacts_under_budget_keeps_system_and_tail(self):
        messages = [{"role": "system", "content": "sys"}]
        for i in range(30):
            messages.append({"role": "tool", "content": "x" * 5000})
            messages.append({"role": "user", "content": f"task {i}"})
        out = compact(messages, budget_chars=20_000, keep_last=6)
        total = sum(len(str(m.get("content") or "")) for m in out)
        self.assertLessEqual(total, 20_000)
        self.assertEqual(out[0]["content"], "sys")
        self.assertEqual(out[-1]["content"], "task 29")

    def test_noop_under_budget(self):
        messages = [{"role": "system", "content": "sys"},
                    {"role": "user", "content": "hi"}]
        self.assertEqual(compact(messages), messages)


if __name__ == "__main__":
    unittest.main()
