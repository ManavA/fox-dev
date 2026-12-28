#!/usr/bin/env bash
# Pre-release checks for fox-dev. Run from anywhere: bash scripts/check.sh
set -euo pipefail
cd "$(dirname "$0")/.."
fail=0
for f in .claude-plugin/marketplace.json plugin/.claude-plugin/plugin.json plugin/.codex-plugin/plugin.json; do
  python3 -I -m json.tool "$f" >/dev/null || { echo "invalid JSON: $f"; fail=1; }
done
python3 evals/impact-first/grade.py || fail=1
for d in plugin extras; do
  cmp -s LICENSE $d/LICENSE || { echo "$d/LICENSE differs from LICENSE"; fail=1; }
done
# Frontmatter, links, code fences, SKILL.md size, skill-directory layout and NOTICE.md drift.
python3 -I scripts/check_md.py || fail=1
# The Codex agents carry the same instructions as the Claude Code agents.
python3 -I - <<'PY' || fail=1
import re, sys
try:
    import tomllib
except ModuleNotFoundError:
    tomllib = None
bad = 0
for name in ("implementer", "reviewer"):
    body = open(f"plugin/agents/{name}.md", encoding="utf-8").read().split("---\n", 2)[2].lstrip()
    raw = open(f"plugin/codex-agents/{name}.toml", encoding="utf-8").read()
    if tomllib is not None:
        actual = tomllib.loads(raw)["developer_instructions"]
    else:
        m = re.search(r"^developer_instructions = '''\n(.*?)\n'''", raw, re.S | re.M)
        actual = (m.group(1) + "\n") if m else None
    if actual != body:
        print(f"plugin/codex-agents/{name}.toml differs from plugin/agents/{name}.md")
        bad = 1
sys.exit(bad)
PY
v1=$(python3 -I -c 'import json;print(json.load(open("plugin/.claude-plugin/plugin.json"))["version"])')
v2=$(python3 -I -c 'import json;print(json.load(open("plugin/.codex-plugin/plugin.json"))["version"])')
v3=$(python3 -I -c 'import json;print(json.load(open(".claude-plugin/marketplace.json"))["plugins"][0]["version"])')
[ "$v1" = "$v2" ] && [ "$v1" = "$v3" ] || { echo "version mismatch: $v1 $v2 $v3"; fail=1; }
grep -q "^## $v1" CHANGELOG.md || { echo "CHANGELOG.md has no entry for $v1"; fail=1; }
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
