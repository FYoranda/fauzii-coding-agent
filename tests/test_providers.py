import tempfile
import unittest
from pathlib import Path

from fauzii_agent.client import ClientError
from fauzii_agent.providers import PRESETS, FallbackClient, config_for
from fauzii_agent.skills import load_skills, skills_prompt
from fauzii_agent.todo import TodoList
from fauzii_agent.tools import Workspace


class StubClient:
    def __init__(self, error=None):
        self.error = error

    def chat(self, messages, tools=None):
        if self.error:
            raise self.error
        return {"choices": [{"message": {"content": "ok"}}]}


class ProvidersTest(unittest.TestCase):
    def test_presets_exist(self):
        for name in ("malibu", "openai", "openrouter", "ollama", "lmstudio"):
            self.assertIn(name, PRESETS)

    def test_config_for_reads_key_env(self):
        cfg = config_for("malibu", {"MALIBU_API_KEY": "k"})
        self.assertEqual(cfg.base_url, "https://api.malibu.tech/v1")
        self.assertEqual(cfg.api_key, "k")
        self.assertIn("1214", cfg.model)

    def test_fallback_moves_on_transient(self):
        client = FallbackClient([
            StubClient(ClientError(429, "rate limited")),
            StubClient(),
        ])
        result = client.chat([])
        self.assertEqual(result["choices"][0]["message"]["content"], "ok")
        self.assertEqual(client.last_used, 1)

    def test_fallback_stops_on_bad_request(self):
        client = FallbackClient([
            StubClient(ClientError(400, "bad request")),
            StubClient(),
        ])
        with self.assertRaises(ClientError):
            client.chat([])

    def test_skills_loader(self):
        with tempfile.TemporaryDirectory() as tmp:
            skill_dir = Path(tmp) / "review"
            skill_dir.mkdir()
            (skill_dir / "SKILL.md").write_text("# Review\nBe strict.\n")
            skills = load_skills(tmp)
            self.assertEqual(len(skills), 1)
            self.assertEqual(skills[0].name, "Review")
            self.assertIn("Be strict.", skills_prompt(skills))

    def test_todo_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            todo = TodoList(Workspace(tmp))
            todo.add("write tests")
            todo.add("ship it")
            todo.complete(0)
            rendered = todo.render()
            self.assertIn("[x] write tests", rendered)
            self.assertIn("[ ] ship it", rendered)


if __name__ == "__main__":
    unittest.main()
