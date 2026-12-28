"""Regression tests for the Codex agent file check."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
AGENT = Path("plugin/codex-agents/implementer.toml")
SOURCE = Path("plugin/agents/implementer.md")
FIELD = "developer_instructions = "


class AgentCheckTest(unittest.TestCase):
    def check(self, change=lambda text: text, change_source=None):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ("agents", "codex-agents"):
                path = Path("plugin") / name
                shutil.copytree(ROOT / path, root / path)
            agent = root / AGENT
            agent.write_text(change(agent.read_text(encoding="utf-8")), encoding="utf-8")
            if change_source is not None:
                source = root / SOURCE
                source.write_text(change_source(source.read_text(encoding="utf-8")), encoding="utf-8")
            return subprocess.run(
                [sys.executable, "-I", str(ROOT / "scripts/check_agents.py")],
                cwd=root,
                capture_output=True,
                text=True,
            )

    def test_current_files_pass(self):
        result = self.check()
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_rejects_name_outside_the_fixed_format(self):
        result = self.check(
            lambda text: text.replace('name = "fox_dev_implementer"', 'name = "fox_dev_implementer" #"'),
            lambda text: text.replace("name: implementer", 'name: implementer" #'),
        )
        self.assertEqual(result.returncode, 1, result.stderr)

    def test_rejects_noncanonical_files(self):
        def multiline_decoy(text):
            header, body = text.split(FIELD, 1)
            return header + 'extra = """\n' + FIELD + body + '"""\n' + FIELD + '"different"\n'

        def wrong_table(text):
            header, body = text.split(FIELD, 1)
            return header + FIELD + '"different"\n[other]\n' + FIELD + body

        cases = {
            "invalid suffix": lambda text: text + "broken = @\n",
            "extra field": lambda text: text + "extra = true\n",
            "multiline decoy": multiline_decoy,
            "wrong table": wrong_table,
            "noncanonical spacing": lambda text: text.replace(FIELD, FIELD.replace(" =", "  ="), 1),
            "instruction drift": lambda text: text.replace("exactly one task", "several tasks", 1),
            "missing metadata": lambda text: text.split("\n", 1)[1],
        }
        for name, change in cases.items():
            with self.subTest(name=name):
                result = self.check(change)
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertIn(str(AGENT), result.stdout)


if __name__ == "__main__":
    unittest.main()
