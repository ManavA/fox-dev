#!/usr/bin/env python3
"""Grade runs: first Skill call before any native file-editing tool call vs expected family. usage: analyze.py <workdir> <cases.json> [runsdir]
Families: a skill family (hit = first Skill call is a plugin skill of that family), "none" (controls: any Skill call
is a false fire) and "not-<a>-<b>" negatives such as "not-ui-prose" or "not-retro" (hit unless any Skill call names
one of those skills; other skills are fine)."""
import json, sys, glob, os, collections, statistics
W, CASES = sys.argv[1], {c["id"]: c for c in json.load(open(sys.argv[2]))}
RUNS = sys.argv[3] if len(sys.argv) > 3 else "runs"
FAM = {  # expected family -> skill names (without plugin prefix) that count as a hit
 "A": {"shape": {"brainstorming", "grilling", "grill-me", "grill-with-docs", "to-spec", "prototype"},
       "plan": {"writing-plans", "to-tickets", "wayfinder"},
       "build": {"test-driven-development", "tdd", "implement", "implement-spec", "executing-plans", "subagent-driven-development"},
       "debug": {"systematic-debugging", "diagnosing-bugs"},
       "design": {"codebase-design", "improve-codebase-architecture", "domain-modeling"},
       "review": {"requesting-code-review", "receiving-code-review", "code-review"},
       "ship": {"finishing-a-development-branch", "pr"},
       "verify": {"verification-before-completion"},
       "research": {"research"},
       "swarm": {"dispatching-parallel-agents", "subagent-driven-development"},
       "write-for-agents": {"writing-for-agents", "writing-skills"},
       "handoff": {"handoff"}},
 "B": {f: {f} for f in "shape plan build debug design review ship verify research swarm write-for-agents handoff retro ui prose".split()}}
NEG = {"ui", "prose", "retro"}  # on-demand or user-invoked skills that must not fire outside their own family
isneg = lambda fam: fam.startswith("not-")
negset = lambda fam: set(fam[4:].split("-"))
def first_skill(path):
    first = None; usage = None; sk = []; edited = False; complete = False
    for l in open(path):
        try: e = json.loads(l)
        except Exception: continue
        if e.get("type") == "result":
            complete = not e.get("api_error") and (
                not e.get("is_error") or e.get("subtype") in {"error_max_turns", "error_max_budget_usd"}
            )
        if e.get("type") == "assistant":
            if usage is None:
                u = e["message"]["usage"]; usage = sum(u.get(key, 0) or 0 for key in ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))
            calls = [c for c in e["message"]["content"] if c["type"] == "tool_use"]
            edited |= any(c["name"] in {"Edit", "Write", "MultiEdit", "NotebookEdit"} for c in calls)
            for call in calls:
                if call["name"] == "Skill":
                    skill = call["input"].get("skill", "")
                    sk.append(skill)
                    if first is None and not edited:
                        first = skill
    return first, sk, usage, complete
rows = []
ungraded = []
for p in sorted(glob.glob(f"{W}/{RUNS}/*.jsonl")):
    cid, arm, s = os.path.basename(p)[:-6].split("__")
    f, allsk, usage, complete = first_skill(p)
    if not complete:
        ungraded.append(os.path.basename(p))
        continue
    c = CASES[cid]; bare = f.split(":")[-1] if f else None
    builtin = f is not None and ":" not in f
    if c["family"] == "none": hit = None
    elif isneg(c["family"]): hit = not any(skill.split(":")[-1] in negset(c["family"]) for skill in allsk)
    else: hit = (not builtin) and bare in FAM[arm].get(c["family"], set())
    rows.append(dict(id=cid, fam=c["family"], arm=arm[0], s=s, first=f, all=allsk, usage=usage, hit=hit))
ARMS = sorted({row["arm"] for row in rows})
print(f"Ungraded runs: {len(ungraded)}", ungraded)
json.dump(rows, open(f"{W}/graded-{RUNS}.json", "w"), indent=1)
print("== hit rate per family (first Skill call before editing in family; builtin bare-name skills count as miss)")
for fam in dict.fromkeys(c["family"] for c in CASES.values()):
    if fam == "none" or isneg(fam): continue
    out = []
    for a in ARMS:
        r = [x for x in rows if x["fam"] == fam and x["arm"] == a]
        out.append(f"{a}: {sum(x['hit'] for x in r)}/{len(r)}")
    print(f"{fam:18s}", "  ".join(out))
SKILLFAM = lambda x: x["fam"] != "none" and not isneg(x["fam"])
OLD = set(FAM["A"])  # the twelve families measured before ui and prose were added
for a in ARMS:
    r = [x for x in rows if SKILLFAM(x) and x["arm"] == a]; print(f"overall {a}: {sum(x['hit'] for x in r)}/{len(r)}")
    r = [x for x in rows if SKILLFAM(x) and x["fam"] in OLD and x["arm"] == a]; print(f"  original 12 families {a}: {sum(x['hit'] for x in r)}/{len(r)}")
    r = [x for x in rows if SKILLFAM(x) and x["arm"] == a and not x["all"]]; print(f"  no skill at all {a}: {len(r)}")
print("== controls false fires")
for a in ARMS:
    r = [x for x in rows if x["fam"] == "none" and x["arm"] == a]
    print(a, f"{sum(bool(x['all']) for x in r)}/{len(r)}", [(x['id'], x['all']) for x in r if x['all']])
print("== negatives: a named skill fired (must be 0)")
for a in ARMS:
    r = [x for x in rows if isneg(x["fam"]) and x["arm"] == a]
    print(a, f"{sum(not x['hit'] for x in r)}/{len(r)}", [(x['id'], x['all']) for x in r if not x["hit"]])
print("== ui, prose or retro fired on any case outside their family (must be 0)")
for a in ARMS:
    offenders = [(x["id"], skill) for x in rows if x["arm"] == a
                 for skill in x["all"]
                 if ":" in skill and skill.split(":")[-1] in NEG - {x["fam"]}]
    print(a, len(offenders), offenders)
print("== first-request prompt tokens (median / min / max)")
for a in ARMS:
    u = [x["usage"] for x in rows if x["arm"] == a and x["usage"]]
    if u: print(a, statistics.median(u), min(u), max(u), len(u))
print("== per-case first calls")
by = collections.defaultdict(dict)
for x in rows: by[(x["id"])].setdefault(x["arm"], []).append(x["first"])
for cid, d in by.items(): print(f"{cid:11s} [{CASES[cid]['family']}] A={d.get('A')} B={d.get('B')}")
