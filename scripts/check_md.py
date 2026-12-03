"""Markdown guards for the shipped trees. usage: python3 -I scripts/check_md.py [repo-root]
Prints one line per problem and exits 1 if any guard fails."""
import os, re, sys
from urllib.parse import unquote
from glob import glob

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), ".."))
TREES = ["plugin", "extras"]
SKILL_DIRS = ["plugin/skills", "extras/skills"]
MAX_SKILL_BYTES = 20000
UPSTREAMS = ["mattpocock-skills", "superpowers", "agent-skills"]
problems = []


def rel(p):
    return os.path.relpath(p, ROOT)


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def shipped_md():
    out = []
    for t in TREES:
        out += glob(os.path.join(ROOT, t, "**", "*.md"), recursive=True)
    return sorted(out)


def skill_files():
    return sorted(glob(os.path.join(ROOT, "plugin/skills/*/SKILL.md")) + glob(os.path.join(ROOT, "extras/skills/*/SKILL.md")))


def skill_names():
    return sorted(os.path.basename(os.path.dirname(p)) for p in skill_files())


def frontmatter(p):
    lines = read(p).split("\n")
    if not lines or lines[0].strip() != "---":
        problems.append(f"{rel(p)}: no frontmatter")
        return
    try:
        end = lines.index("---", 1)
    except ValueError:
        problems.append(f"{rel(p)}: frontmatter is not closed")
        return
    seen = {}
    for n, line in enumerate(lines[1:end], 2):
        if not line.strip() or line.lstrip().startswith("#") or line[0] in " \t-":
            continue
        m = re.match(r"([A-Za-z0-9_-]+):(?:\s+(.*))?$", line)
        if not m:
            problems.append(f"{rel(p)}:{n}: unparsable frontmatter line")
            continue
        key, value = m.group(1), (m.group(2) or "").strip()
        if key in seen:
            problems.append(f"{rel(p)}:{n}: duplicate key '{key}' (first on line {seen[key]})")
        seen[key] = n
        if value[:1] not in "\"'[{|>":
            if ": " in value or value.endswith(":"):
                problems.append(f"{rel(p)}:{n}: unquoted value with ': ' or a trailing ':' in '{key}'; quote it")
            if value[:1] and value[0] in "`@%&*!,]}#" or re.match(r"[-?:](\s|$)", value):
                problems.append(f"{rel(p)}:{n}: unquoted value in '{key}' starts with a YAML indicator; quote it")
        if key in ("name", "description") and not value.strip("\"'").strip():
            problems.append(f"{rel(p)}:{n}: empty {key}")
    for key in ("name", "description"):
        if key not in seen:
            problems.append(f"{rel(p)}: missing {key}")


def scan_fences(text):
    """Return (lines inside fenced code, fence lines included; (mark, line) of an unclosed fence or None)."""
    fence, code = None, set()
    for n, line in enumerate(text.split("\n"), 1):
        m = re.match(r"\s*(`{3,}|~{3,})(.*)$", line)
        if m:
            mark, rest = m.groups()
            if fence is None:
                fence = (mark, n)
            elif mark[0] == fence[0][0] and len(mark) >= len(fence[0]) and not rest.strip():
                fence = None
                code.add(n)
        if fence is not None:
            code.add(n)
    return code, fence


def prose_lines(text):
    """Yield (line number, line) outside fenced code, with inline code removed."""
    code, _ = scan_fences(text)
    for n, line in enumerate(text.split("\n"), 1):
        if n not in code:
            yield n, re.sub(r"`[^`]*`", "", line)


TITLE = r"(?:\s+(?:\"[^\"]*\"|'[^']*'|\([^)]*\)))?"
LINK = re.compile(
    r"\]\(\s*(?:<([^>\n]*)>|([^)\s<]+))" + TITLE + r"\s*\)"
    r"|^\s*\[(?!\^)[^\]]+\]:\s*(?:<([^>\n]*)>|(\S+))"
)


def links(p):
    tree = os.path.join(ROOT, rel(p).split(os.sep)[0])
    for n, line in prose_lines(read(p)):
        for m in LINK.finditer(line):
            target = next(g for g in m.groups() if g is not None)
            if re.match(r"[A-Za-z][A-Za-z0-9+.-]*:", target) or target.startswith("#"):
                continue
            path = unquote(target.split("#", 1)[0])
            dest = os.path.normpath(os.path.join(os.path.dirname(p), path))
            if os.path.commonpath([dest, tree]) != tree:
                problems.append(f"{rel(p)}:{n}: link '{target}' leaves {rel(tree)}/")
            elif not os.path.exists(dest):
                problems.append(f"{rel(p)}:{n}: link '{target}' points to a missing file")


def fences(p):
    _, fence = scan_fences(read(p))
    if fence:
        problems.append(f"{rel(p)}:{fence[1]}: code fence {fence[0]} is never closed")


def size(p):
    b = os.path.getsize(p)
    if b >= MAX_SKILL_BYTES:
        problems.append(f"{rel(p)}: {b} bytes; keep SKILL.md under {MAX_SKILL_BYTES}")


def layout():
    for d in SKILL_DIRS:
        for dirpath, dirnames, filenames in os.walk(os.path.join(ROOT, d)):
            for x in dirnames:
                if x == "graders":
                    problems.append(f"{rel(os.path.join(dirpath, x))}/: eval graders do not ship in skill directories")
            for x in filenames:
                if re.fullmatch(r"test-.*\.md|CREATION-LOG\.md|prompt\.md", x):
                    problems.append(f"{rel(os.path.join(dirpath, x))}: eval prompts and dev files do not ship in skill directories")


def names(cell, extras=True):
    """Upstream names in a table cell or citation. extras=False drops '(+ supporting file)' names."""
    cell = re.sub(r"\(\+\s*([^)]*)\)", r", \1" if extras else "", cell)
    cell = re.sub(r"\([^)]*\)", "", cell)
    return {x.strip() for x in cell.split(",") if x.strip()}


def notice():
    copies = ["NOTICE.md", "plugin/NOTICE.md", "extras/NOTICE.md"]
    text = read(os.path.join(ROOT, copies[0]))
    with open(os.path.join(ROOT, copies[0]), "rb") as f:
        raw = f.read()
    for c in copies[1:]:
        with open(os.path.join(ROOT, c), "rb") as f:
            if f.read() != raw:
                problems.append(f"{c} differs from NOTICE.md")
    table, rows = False, {}
    for line in text.split("\n"):
        if line.startswith("## "):
            table = line.startswith("## Which fox-dev file")
        if not table or not line.startswith("| ") or line.startswith("| fox-dev ") or line.startswith("|---"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        for entry in re.sub(r"\([^)]*\)", "", cells[0]).split(","):
            rows[entry.strip()] = {u: (names(c), names(c, extras=False)) for u, c in zip(UPSTREAMS, cells[1:])}
    skills = skill_names()
    for entry in rows:
        if entry.startswith("agents/"):
            if not os.path.exists(os.path.join(ROOT, "plugin", entry + ".md")):
                problems.append(f"NOTICE.md: table names {entry}, but plugin/{entry}.md does not exist")
        elif entry not in skills:
            problems.append(f"NOTICE.md: table names skill '{entry}', but no plugin/skills or extras/skills directory has it")
    m = re.search(r"The ((?:`[\w-]+`(?:, | and )?)+) skills are\s+original fox-dev text", text)
    original = set(re.findall(r"`([\w-]+)`", m.group(1))) if m else set()
    for s in skills:
        if s not in rows and s not in original:
            problems.append(f"NOTICE.md: skill '{s}' is neither in the table nor listed as original text")
    words = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty".split()
    derived = [s for s in skills if s in rows and s not in original]
    m = re.search(r"(\w+) of its (\w+) skills", text)
    for got, want, what in [(m and m.group(2), len(skills), "shipped"), (m and m.group(1), len(derived), "derived")]:
        if not got or got.lower() not in words or words.index(got.lower()) != want:
            problems.append(f"NOTICE.md: {what} skill count '{got or '?'}' does not match the {want} {what} skills")
    for p in skill_files():
        s = os.path.basename(os.path.dirname(p))
        line = next((l for l in read(p).split("\n") if l.startswith("Derived from:")), None)
        if line is None:
            if s in derived:
                problems.append(f"{rel(p)}: derived skill has no Derived from line")
            continue
        if s not in rows:
            problems.append(f"{rel(p)}: has a Derived from line but no NOTICE.md table row")
            continue
        body = re.sub(r"\s*\(MIT, see NOTICE\.md\)\.?\s*$", "", line[len("Derived from:"):])
        cited = {}
        for part in body.split(";"):
            part = part.strip()
            up = next((u for u in UPSTREAMS if part.startswith(u + " ")), None)
            if up is None:
                problems.append(f"{rel(p)}: Derived from names an unknown upstream in '{part}'")
                continue
            cited[up] = names(part[len(up):])
        for up in UPSTREAMS:
            listed, required = rows[s][up]
            got = cited.get(up, set())
            for n in sorted(got - listed):
                problems.append(f"{rel(p)}: Derived from cites {up} {n}, which the NOTICE.md row for {s} omits")
            for n in sorted(required - got):
                problems.append(f"{rel(p)}: the NOTICE.md row for {s} lists {up} {n}, which Derived from omits")


for p in skill_files() + sorted(glob(os.path.join(ROOT, "plugin/agents/*.md"))):
    frontmatter(p)
for p in shipped_md():
    links(p)
    fences(p)
for p in skill_files():
    size(p)
layout()
notice()
for x in problems:
    print(x)
sys.exit(1 if problems else 0)
