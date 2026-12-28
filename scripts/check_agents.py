"""Check the fixed Codex agent format against the Claude Code agent files."""
import json
from pathlib import Path
import re
import sys


def matches(name, source, codex):
    # Require the four assignments in order, with a literal multiline body.
    _, metadata, body = source.split("---\n", 2)
    fields = dict(line.split(": ", 1) for line in metadata.splitlines())
    body = body.lstrip()
    if fields["name"] != name or not re.fullmatch(r"[a-z]+", fields["effort"]):
        return False
    if not body.endswith("\n") or "'''" in body or re.search(r"[\x00-\x08\x0b-\x1f\x7f]", body):
        return False

    description = json.dumps(fields["description"], ensure_ascii=False).replace("\x7f", r"\u007f")
    expected = (
        f'name = "fox_dev_{name}"\n'
        f"description = {description}\n"
        f'model_reasoning_effort = "{fields["effort"]}"\n'
        "developer_instructions = '''\n"
        f"{body}'''\n"
    )
    return codex == expected


def main():
    failed = False
    for name in ("implementer", "reviewer"):
        source = Path(f"plugin/agents/{name}.md")
        codex = Path(f"plugin/codex-agents/{name}.toml")
        try:
            valid = matches(name, source.read_text(encoding="utf-8"), codex.read_bytes().decode("utf-8"))
        except (OSError, ValueError, KeyError):
            valid = False
        if not valid:
            print(f"{codex} must match {source} in the fixed agent format")
            failed = True
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
