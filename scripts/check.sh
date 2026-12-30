#!/usr/bin/env bash
# Pre-release checks for fox-dev. Run from anywhere: bash scripts/check.sh
set -euo pipefail
cd "$(dirname "$0")/.."
fail=0
python3 evals/impact-first/grade.py || fail=1
for d in plugin extras; do
  cmp -s LICENSE $d/LICENSE || { echo "$d/LICENSE differs from LICENSE"; fail=1; }
done
# Frontmatter, links, code fences, SKILL.md size, skill-directory layout and NOTICE.md drift.
python3 -I scripts/check_md.py || fail=1
# The Codex agents carry the same instructions as the Claude Code agents.
python3 -I scripts/check_agents.py || fail=1
python3 -I -m unittest discover -s scripts -p 'test_*.py' || fail=1
# Core, extras and both marketplace entries ship together.
python3 -I - <<'PYTHON' || fail=1
import json
from pathlib import Path
import sys

marketplace = json.loads(Path(".claude-plugin/marketplace.json").read_text())
entries = marketplace["plugins"]
if sorted(p["name"] for p in entries) != ["fox-dev", "fox-dev-extras"]:
    sys.exit("Marketplace must contain one core entry and one extras entry")
versions = {"marketplace": marketplace["metadata"]["version"]}
versions.update({p["name"] + " marketplace entry": p["version"] for p in entries})
for directory in ("plugin", "extras"):
    for host in ("claude", "codex"):
        path = Path(directory) / f".{host}-plugin/plugin.json"
        versions[str(path)] = json.loads(path.read_text())["version"]
version = versions["marketplace"]
unmatched = {name: value for name, value in versions.items() if value != version}
first_release = next(
    (line for line in Path("CHANGELOG.md").read_text().splitlines()
     if line.startswith("## ") and line != "## Unreleased"),
    None,
)
if unmatched:
    print(f"Version mismatch with marketplace {version}: {unmatched}")
if first_release != f"## {version}":
    print(f"First released version in CHANGELOG.md must be {version}")
sys.exit(bool(unmatched or first_release != f"## {version}"))
PYTHON
# Machine paths must not ship. Keep any private-name pattern out of this public file; pass it in
# FOXDEV_PRIVATE_RE (an extended regex) to check for those too.
re='/(ho''me|Us''ers)/[A-Za-z]'"${FOXDEV_PRIVATE_RE:+|$FOXDEV_PRIVATE_RE}"
if git grep -nIiE "$re" -- .; then echo "machine paths or private names found"; fail=1; fi
if command -v claude >/dev/null; then
  claude plugin validate . >/dev/null 2>&1 || { echo "claude plugin validate . failed"; fail=1; }
  claude plugin validate ./plugin >/dev/null 2>&1 || { echo "claude plugin validate ./plugin failed"; fail=1; }
fi
[ "$fail" = 0 ] && echo "all checks passed"
exit "$fail"
