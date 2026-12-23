import tempfile
import unittest
from pathlib import Path

from fauzii_agent.tools import ToolError, Workspace, dispatch


class WorkspaceTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.ws = Workspace(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_write_read_roundtrip(self):
        self.ws.write_file("src/app.py", "print('hi')\n")
        self.assertEqual(self.ws.read_file("src/app.py"), "print('hi')\n")
        self.assertIn("src/app.py", self.ws.list_files())

    def test_path_escape_blocked(self):
        with self.assertRaises(ToolError):
            self.ws.read_file("../outside.txt")
        with self.assertRaises(ToolError):
            self.ws.write_file("../../evil.txt", "x")

    def test_search(self):
        self.ws.write_file("a.py", "def login():\n    pass\n")
        hits = self.ws.search(r"def login")
        self.assertEqual(len(hits), 1)
        self.assertTrue(hits[0].startswith("a.py:1:"))

    def test_command_allowlist(self):
        out = self.ws.run_command(["python3", "-c", "print(2 + 2)"])
        self.assertIn("exit=0", out)
        self.assertIn("4", out)
        with self.assertRaises(ToolError):
            self.ws.run_command(["rm", "-rf", "/"])

    def test_dispatch_unknown_tool(self):
        self.assertIn("unknown tool", dispatch(self.ws, "nope", {}))


if __name__ == "__main__":
    unittest.main()
