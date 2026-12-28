"""Runs the worktree inventory of the ship skill in a scratch repository."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "plugin/skills/ship/worktree-files.sh"


class ShipInventoryTest(unittest.TestCase):
    def inventory(self, *paths, repo=None, submodule=False, links=(), index_flag=None):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            git = ["git", "-c", "user.name=t", "-c", "user.email=t@example.org", "-C", directory]
            subprocess.run([*git, "init", "-q"], check=True)
            (root / ".gitignore").write_text("node_modules/\nbuild/\n*.local.ini\n")
            if index_flag:
                (root / "tracked.txt").write_text("original")
            subprocess.run([*git, "add", "."], check=True)
            subprocess.run([*git, "commit", "-qm", "start"], check=True)
            if index_flag:
                subprocess.run([*git, "update-index", index_flag, "tracked.txt"], check=True)
                (root / "tracked.txt").write_text("local edits")
            for path in paths:
                (root / path).parent.mkdir(parents=True, exist_ok=True)
                (root / path).write_text("x")
            if repo:
                subprocess.run(["git", "init", "-q", str(root / repo)], check=True)
                (root / repo / "work.c").write_text("x")
            if submodule:
                subprocess.run([*git, "-c", "protocol.file.allow=always",
                                "submodule", "add", "-q", directory, "component"], check=True)
                subprocess.run([*git, "commit", "-qam", "record component"], check=True)
                private = root / "component" / "build" / "private.txt"
                private.parent.mkdir()
                private.write_text("outside the index")
            for path in links:
                location = root / path
                location.parent.mkdir(parents=True, exist_ok=True)
                location.symlink_to("missing")
            return subprocess.run(["sh", str(SCRIPT)], cwd=root, capture_output=True, text=True, check=True).stdout

    def test_clean_worktree_prints_nothing(self):
        self.assertEqual(self.inventory(), "")

    def test_lists_private_names_at_every_depth(self):
        private = [
            "deploy.local.ini",
            "build/deploy.local.ini",
            "node_modules/dependency/private/owner-note.txt",
            "node_modules/a/signing.pem",
            "build/client credentials.json",
            "build/städte.csv",
            "new file.txt",
        ]
        shown = self.inventory(*private)
        for path in private:
            self.assertIn(json.dumps(path), shown)

    def test_lists_unknown_files_even_with_build_suffixes(self):
        shown = self.inventory("build/handwritten.js", "node_modules/pkg/custom.c")
        self.assertIn("build/handwritten.js", shown)
        self.assertIn("node_modules/pkg/custom.c", shown)

    def test_escapes_control_characters_and_reports_symlinks(self):
        shown = self.inventory("build/signing.pem\n", links=["build/local-link"])
        self.assertIn(r"build/signing.pem\n", shown)
        self.assertIn("build/local-link", shown)
        self.assertEqual(len(shown.splitlines()), 2)

    def test_lists_ignored_submodule_files(self):
        self.assertIn("component/build/private.txt", self.inventory(submodule=True))

    def test_reports_an_embedded_repository(self):
        self.assertIn("contents not listed", self.inventory(repo="build/inner"))

    def test_linked_worktree_reports_ignored_file(self):
        with tempfile.TemporaryDirectory() as directory:
            parent = Path(directory) / "repo"
            worktree = Path(directory) / "linked"
            parent.mkdir()
            git = ["git", "-c", "user.name=t", "-c", "user.email=t@example.org", "-C", str(parent)]
            subprocess.run([*git, "init", "-q"], check=True)
            (parent / ".gitignore").write_text("*.priv\n")
            subprocess.run([*git, "add", ".gitignore"], check=True)
            subprocess.run([*git, "commit", "-qm", "start"], check=True)
            subprocess.run([*git, "worktree", "add", "-q", "--detach", str(worktree)], check=True)
            private = worktree / "local.priv"
            private.write_text("keep")
            result = subprocess.check_output(["sh", str(SCRIPT)], cwd=worktree, text=True)
            self.assertIn("local.priv", result)
            self.assertTrue(private.exists())

    def test_flags_files_hidden_by_index(self):
        for flag in ("--assume-unchanged", "--skip-worktree"):
            with self.subTest(flag=flag):
                self.assertIn('index hides changes "tracked.txt"', self.inventory(index_flag=flag))

    def test_flags_nested_git_file(self):
        self.assertIn("build/nested", self.inventory("build/nested/.git"))

    def test_fails_outside_a_repository(self):
        with tempfile.TemporaryDirectory() as directory:
            result = subprocess.run(["sh", str(SCRIPT)], cwd=directory, capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()
