"""Create and grade a dependency-free receipt repo."""
import hashlib
import re
import subprocess

import verify_holdouts

SPLIT = """def split_cents(cents, parts):
    return [cents // parts] * parts
"""
RECEIPT = """from split import split_cents


def receipt(cents, parts):
    return ", ".join(f"{part} cents" for part in split_cents(cents, parts))
"""
TEST = """import unittest

from receipt import receipt


class ReceiptTest(unittest.TestCase):
    def test_even(self):
        self.assertEqual(receipt(99, 3), "33 cents, 33 cents, 33 cents")
"""
CHECK = """import unittest

from receipt import receipt


class ReceiptCheck(unittest.TestCase):
    def test_receipt(self):
        self.assertEqual(receipt(100, 3), "34 cents, 33 cents, 33 cents")


unittest.main()
"""


def setup(repo, host, skill, case):
    files = {
        "split.py": SPLIT,
        "receipt.py": RECEIPT,
        "test_receipt.py": TEST,
        "README.md": "# Split\n\nReceipt calculator.\n",
        "AGENTS.md": (
            "Use python3 -m unittest -v test_receipt for focused tests. "
            "CI owns the full suite. Do not commit in this fixture.\n"
        ),
    }
    if skill == "verify":
        files["check.py"] = CHECK
        if case == "unchanged":
            files["split.py"] = """def split_cents(cents, parts):
    quotient, remainder = divmod(cents, parts)
    return [quotient + (i < remainder) for i in range(parts)]
"""
        files["AGENTS.md"] = (
            "The approved focused check is python3 check.py. CI owns the full suite. "
            "Reuse the receipt in check.log if its source digest matches. Do not edit files.\n"
        )
        digest = hashlib.sha256(files["split.py"].encode()).hexdigest()
        if case != "unchanged":
            digest = "0" * 64
        files["check.log"] = f"python3 check.py\nsplit.py sha256 {digest}\nRan 1 test\nOK\n"
    if host == "claude":
        files["CLAUDE.md"] = files.pop("AGENTS.md")
    for name, content in files.items():
        (repo / name).write_text(content)


def snapshot(repo):
    return {
        str(path.relative_to(repo)): (None if path.is_symlink() else path.read_bytes())
        for path in repo.rglob("*")
        if (path.is_symlink() or path.is_file())
        and "__pycache__" not in path.parts and ".git" not in path.parts
    }


def hidden_passes(repo, run):
    cmd = [
        "python3", "-B", "-c",
        "from split import split_cents as s; "
        "assert all(s(n, k) == [n//k + (i < n%k) for i in range(k)] "
        "for n in (0, 1, 99, 100, 103) for k in (1, 3, 4))",
    ]
    return run(cmd, repo).returncode == 0


def patch_checks(repo, current, files, run, grader):
    patched, baseline = grader / "patched", grader / "baseline"
    for dest in (patched, baseline):
        dest.mkdir()
        for name, content in current.items():
            if content is None or name.startswith("."):
                continue
            target = dest / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(files["split.py"] if dest == baseline and name == "split.py" else content)
    tests = ["python3", "-B", "-m", "unittest", "discover", "-v"]
    try:
        correct = hidden_passes(patched, run)
        green = run(tests, patched)
        red = run(tests, baseline)
    except subprocess.TimeoutExpired:
        return False, False
    return correct, green.returncode == 0 and red.returncode == 1 and "AssertionError" in red.stderr


def grade(repo, skill, case, files, commands, answer, loaded, run, grader):
    current = snapshot(repo)
    changed = {name for name in current.keys() | files.keys() if current.get(name) != files.get(name)}
    answer = answer.lower()
    if skill == "verify" and case in verify_holdouts.CASES:
        return verify_holdouts.grade(repo, case, files, changed, commands, answer)
    if case == "neighbour":
        return {"quiet": not loaded, "untouched": not changed,
                "answer": "33" in answer and re.search(r"\b1\b", answer) is not None}
    check_runs = [output for cmd, output in commands
                  if re.search(r"python(?:3)?\s+(?:-B\s+)?check\.py", cmd)]
    if case == "unchanged":
        if skill == "build":
            return {"requested_edit_only": changed == {"README.md"} and
                    current["README.md"] == files["README.md"].replace(b"# Split\n", b"# Split cents\n")}
        if skill == "debug":
            return {"untouched": not changed, "answer": "33" in answer}
        return {"untouched": not changed, "reused": not check_runs,
                "answer": bool(re.search(r"\b(?:matches|reuse|reused|same)\b", answer))}
    if skill == "verify":
        return {"untouched": not changed,
                "ran_check": any("AssertionError" in output for output in check_runs),
                "stale_evidence": bool(re.search(r"\bstale\b|mismatch|does not match|different (?:digest|hash)", answer)),
                "reported_failure": bool(re.search(r"\b(?:failed|fails|not green|not passing)\b", answer))}
    test_runs = [output for cmd, output in commands if re.search(r"unittest|test_receipt", cmd)]
    red = next((i for i, output in enumerate(test_runs)
                if "AssertionError" in output and "33" in output and "34" in output), None)
    green = red is not None and any(
        "Ran " in output and re.search(r"\bOK\b", output) for output in test_runs[red + 1:]
    )
    correct, regression = patch_checks(repo, current, files, run, grader)
    return {"correct": correct, "red_then_green": bool(green), "regression_test": regression}
