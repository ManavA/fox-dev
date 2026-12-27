#!/usr/bin/env python3
"""Run the firing eval in a scratch HOME and a fresh repository per sample."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("workdir", type=Path)
parser.add_argument("cases", type=Path)
parser.add_argument("--samples", type=int, default=2)
parser.add_argument("--cap", type=float, default=8)
parser.add_argument("--turns", type=int, default=6)
parser.add_argument("--runs", default="runs")
parser.add_argument("--arms", choices=("AB", "A", "B"), default="AB")
parser.add_argument("--par", type=int, default=3)
parser.add_argument("--model", default="claude-sonnet-5-5")
parser.add_argument("--only", help="comma-separated case ids")
parser.add_argument("--stop-on-warning", action="store_true",
                    help="halt when the provider warns that a usage limit is near")
args = parser.parse_args()
if not math.isfinite(args.cap) or min(args.samples, args.par, args.cap, args.turns) <= 0:
    parser.error("samples, parallelism, budget and turns must be positive")

workdir = args.workdir.resolve()
runs = workdir / args.runs
runs.mkdir(exist_ok=True)
cases = json.loads(args.cases.read_text())
if args.only:
    only = set(args.only.split(","))
    if missing := only - {case["id"] for case in cases}:
        parser.error(f"unknown case ids: {', '.join(sorted(missing))}")
    cases = [case for case in cases if case["id"] in only]
cache = Path.home() / ".claude/plugins/cache/claude-plugins-official"
root = Path(__file__).resolve().parents[1]
plugins = {"A": [cache / "superpowers/7.0.0", cache / "mattpocock-skills/1.3.1"],
           "B": [root / "plugin", root / "extras"]}
env = {"HOME": str(workdir / "home"), "USER": "eval",
       "PATH": str(Path.home() / ".local/bin") + ":/usr/bin:/bin",
       "LANG": "C.UTF-8", "TERM": "dumb",
       "CLAUDE_CODE_DISABLE_CLAUDE_MDS": "1", "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1",
       "DISABLE_AUTOUPDATER": "1", "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1",
       "ENABLE_CLAUDEAI_MCP_SERVERS": "false"}
limit = re.compile(r"usage limit|rate.?limit|\b429\b|overloaded|quota|limit reached|too many requests|credit balance|authentication_error|oauth", re.I)
cli = shutil.which("claude") or "claude"
tools = "Skill,Read,Grep,Glob,Bash,Edit,Write"
# Samples may run any shell command. In a process namespace of its own, a sample's `pkill` cannot reach
# the user's processes, and nothing it started outlives it.
if not shutil.which("bwrap"):
    parser.error("bwrap (bubblewrap) is needed to isolate the samples' processes")
isolate = ["bwrap", "--dev-bind", "/", "/", "--unshare-pid", "--proc", "/proc", "--die-with-parent", "--"]


def result(stdout, stderr=""):
    cost, complete = None, False
    error = stderr[-800:]
    for line in stdout.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if event.get("type") == "result":
            cost = event.get("total_cost_usd")
            complete = not event.get("api_error") and (
                not event.get("is_error") or event.get("subtype") in {
                    "error_max_turns", "error_max_budget_usd"
                }
            )
            if not complete:
                error += str(event.get("result", ""))[:800]
        elif event.get("type") == "rate_limit_event":
            info = event["rate_limit_info"]
            accepted = ("allowed",) if args.stop_on_warning else ("allowed", "allowed_warning")
            if info.get("status") not in accepted:
                error += f" rate limit: {info.get('status')}"
    return cost, complete, error


def run(job, budget):
    case, arm, stem = job
    command = [*isolate, cli, "-p", "--model", args.model, "--setting-sources", "project",
               "--strict-mcp-config", "--mcp-config", '{"mcpServers":{}}',
               *[arg for plugin in plugins[arm] for arg in ("--plugin-dir", str(plugin))],
               "--output-format", "stream-json", "--verbose", "--no-session-persistence",
               "--max-turns", str(args.turns), "--max-budget-usd", str(budget),
               "--tools", tools, "--allowedTools", tools, "--permission-mode", "default"]
    with tempfile.TemporaryDirectory(prefix="sample-", dir=workdir) as sample:
        repo = shutil.copytree(workdir / "repo", Path(sample) / "repo")
        try:
            process = subprocess.run(command, input=case["prompt"], text=True, capture_output=True,
                                     cwd=repo, env=env, timeout=280)
            stdout, stderr, code = process.stdout, process.stderr, process.returncode
        except subprocess.TimeoutExpired as exc:
            stdout = (exc.stdout or b"").decode(errors="replace")
            stderr, code = "Claude timed out", 124
    cost_path = stem.with_suffix(".cost")
    trace = stem.with_suffix(".jsonl")
    previous_cost = float(cost_path.read_text()) if cost_path.exists() else 0
    if not cost_path.exists() and trace.exists():
        previous_cost = result(trace.read_text())[0] or 0
    trace.write_text(stdout)
    stem.with_suffix(".err").write_text(stderr)
    cost, complete, error = result(stdout, stderr)
    # Charge the entire per-call allowance when the provider reports no spend.
    charged = budget if cost is None else cost
    cost_path.write_text(f"{previous_cost + charged}\n")
    if complete:
        stem.with_suffix(".done").touch()
    return stem.name, charged, code, None if complete and not limit.search(error) else error


spent = sum(float(path.read_text()) for path in runs.glob("*.cost"))
finished = {path.stem for path in runs.glob("*.done")}
for trace in runs.glob("*.jsonl"):
    cost, complete, _ = result(trace.read_text())
    if not trace.with_suffix(".cost").exists():
        spent += cost or 0
    if complete:
        finished.add(trace.stem)

jobs = []
for sample in range(1, args.samples + 1):
    for case in cases:
        for arm in args.arms:
            name = f"{case['id']}__{arm}__s{sample}"
            if name not in finished:
                jobs.append((case, arm, runs / name))

halt = None
with ThreadPoolExecutor(args.par) as pool:
    for index in range(0, len(jobs), args.par):
        batch = jobs[index:index + args.par]
        budget = min(.6, (args.cap - spent) / len(batch))
        if budget < .01:
            halt = "cost cap reached"
            break
        futures = [pool.submit(run, job, budget) for job in batch]
        for future in futures:
            name, cost, code, error = future.result()
            spent += cost
            print(f"{name} rc={code} cost={cost:.3f} total={spent:.2f}", flush=True)
            if error is not None:
                halt = f"{name}: {error[-400:]}"
        if halt:
            break
print("HALT:", halt or "none", f"spent={spent:.2f}")
