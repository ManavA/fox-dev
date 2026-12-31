#!/usr/bin/env python3
"""Compare the current skill, no skill, and a sentence-level trim."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

from fixture import grade, setup, snapshot
import verify_holdouts

HERE = Path(__file__).resolve().parent
SKILLS = HERE.parents[1] / "plugin" / "skills"
ARMS = ("full", "none", "trimmed")
MODELS = {"codex": "gpt-6.2-sol", "claude": "claude-opus-5-6"}


def credentials(host, home):
    """Keep only the incumbent CLI's authentication in a private scratch home."""
    if host == "codex":
        source = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex")) / "auth.json"
        target = home / ".codex/auth.json"
    else:
        source = Path(os.environ.get("CLAUDE_CONFIG_DIR", Path.home() / ".claude"))
        source = source / ".credentials.json"
        target = home / ".claude/.credentials.json"
    if not source.is_file():
        return
    target.parent.mkdir(parents=True, mode=0o700)
    data = json.loads(source.read_text())
    if host == "codex":
        if "tokens" in data:
            data["tokens"]["refresh_token"] = ""
    else:
        login = data.get("claudeAiOauth", {})
        data = {"claudeAiOauth": {k: v for k, v in login.items() if not k.startswith("refreshToken")}}
    target.write_text(json.dumps(data))
    target.chmod(0o600)

def install(repo, host, skill, arm, cuts, baseline=None):
    if arm == "none":
        return None
    destination = repo / (".agents" if host == "codex" else ".claude") / "skills" / skill
    shutil.copytree(SKILLS / skill, destination)
    body = destination / "SKILL.md"
    content = baseline if arm == "full" and baseline is not None else body.read_text()
    if arm == "full" and baseline is not None:
        body.write_text(content)
    if arm == "trimmed":
        for cut in cuts:
            if content.count(cut) != 1:
                raise ValueError(f"{skill}: trim must match exactly once: {cut}")
            content = content.replace(cut + " ", "", 1) if cut + " " in content else content.replace(cut, "", 1)
        body.write_text(content)
    return hashlib.sha256(content.encode()).hexdigest()


def read_trace(stdout, host, skill):
    commands, bash_calls = [], []
    answer, usage = "", {}
    loaded, complete = False, False
    path = re.compile(rf"(?:\.agents|\.claude)/skills/{re.escape(skill)}/SKILL\.md")
    for line in stdout.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        kind = event.get("type")
        if host == "codex":
            item = event.get("item", {})
            if kind == "item.completed" and item.get("type") == "command_execution":
                command = item.get("command", "")
                output = item.get("aggregated_output", "")
                commands.append((command, output))
                loaded |= bool(path.search(command) and "name: " + skill in output)
            if kind == "item.completed" and item.get("type") == "agent_message":
                answer = item.get("text", "")
            if kind == "turn.completed":
                complete, usage = True, event.get("usage", {})
        elif kind in {"assistant", "user"}:
            for block in event.get("message", {}).get("content", []):
                if block["type"] == "tool_use":
                    tool, args = block["name"], block["input"]
                    if tool == "Bash":
                        bash_calls.append((block["id"], args.get("command", "")))
                    target = args.get("file_path", "")
                    loaded |= (tool == "Skill" and args.get("skill", "").split(":")[-1] == skill
                               or tool == "Read" and bool(path.search(target)))
                if block["type"] == "tool_result":
                    for call_id, command in bash_calls:
                        if call_id == block.get("tool_use_id"):
                            commands.append((command, str(block.get("content", ""))))
        elif kind == "result":
            complete = not event.get("is_error")
            answer, usage = event.get("result", ""), event.get("usage", {})
    return commands, answer, loaded, complete, usage


def sandbox(directory):
    return ["bwrap", "--ro-bind", "/", "/", "--tmpfs", str(Path.home()),
            "--tmpfs", "/tmp", "--dev", "/dev", "--bind", str(directory), str(directory),
            "--unshare-pid", "--proc", "/proc", "--die-with-parent"]


def run(args, cli, case_data, cuts, job, baseline=None):
    skill, case, arm, sample = job
    record = dict(skill=skill, case=case, arm=arm, sample=sample)
    with tempfile.TemporaryDirectory(prefix="fox-ablation-", dir="/tmp") as directory:
        scratch = Path(directory)
        home, repo = scratch / "home", scratch / "repo"
        home.mkdir()
        repo.mkdir()
        credentials(args.host, home)
        setup(repo, args.host, skill, case)
        if case in verify_holdouts.CASES:
            verify_holdouts.setup(repo, case)
        record["skill_sha256"] = install(repo, args.host, skill, arm, cuts[skill], baseline)
        files = snapshot(repo)
        env = {
            "PATH": "/usr/local/bin:/usr/bin:/bin", "HOME": str(home), "LANG": "C.UTF-8",
            "TERM": "dumb", "PYTHONDONTWRITEBYTECODE": "1",
            "DISABLE_AUTOUPDATER": "1", "DISABLE_TELEMETRY": "1",
            "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1", "ENABLE_CLAUDEAI_MCP_SERVERS": "false",
            "CODEX_HOME": str(home / ".codex"), "TMPDIR": str(scratch),
        }
        keys = {"codex": ("OPENAI_API_KEY", "CODEX_API_KEY"),
                "claude": ("ANTHROPIC_API_KEY", "CLAUDE_CODE_OAUTH_TOKEN")}
        for key in keys[args.host]:
            if key in os.environ:
                env[key] = os.environ[key]
        prompt = case_data[skill][case]
        if case != "neighbour":
            prompt = f"If a local skill named {skill} is available, read it before working.\n\n{prompt}"
        if args.host == "codex":
            flags = ["exec", "--ephemeral", "--ignore-user-config", "--ignore-rules",
                     "--no-subagents", "--web-search", "disabled", "--sandbox", "workspace-write",
                     "--skip-git-repo-check", "--json"]
        else:
            flags = ["-p", "--output-format", "stream-json", "--verbose",
                     "--no-session-persistence", "--setting-sources", "project",
                     "--strict-mcp-config", "--mcp-config", '{"mcpServers":{}}',
                     "--tools", "Skill,Read,Glob,Grep,Bash,Edit,Write",
                     "--allowedTools", "Skill,Read,Glob,Grep,Bash,Edit,Write",
                     "--permission-mode", "acceptEdits", "--max-turns", "18",
                     "--max-budget-usd", "1"]
        isolate = sandbox(scratch)
        executable = Path(cli).resolve()
        if executable.is_relative_to(Path.home()):
            cli = str(scratch / args.host)
            isolate += ["--ro-bind", str(executable), cli]
        try:
            result = subprocess.run(
                [*isolate, "--", cli, *flags, "--model", args.model, "--effort", "medium", "-"],
                input=prompt, cwd=repo, env=env, capture_output=True, text=True,
                timeout=args.timeout,
            )
        except subprocess.TimeoutExpired:
            return dict(record, error="timeout")
        commands, answer, loaded, complete, usage = read_trace(result.stdout, args.host, skill)
        record.update(loaded=loaded, usage=usage, exit=result.returncode)
        if not complete or result.returncode:
            error_text = result.stderr + result.stdout
            for category in ("bwrap", "quota", "rate limit", "authentication", "refresh token",
                             "401", "429", "sandbox", "unknown model", "unsupported"):
                if category in error_text.lower():
                    return dict(record, error=category)
            return dict(record, error="incomplete CLI run")
        grader = scratch / "grading"
        grader.mkdir()
        return dict(record, checks=grade(
            repo, skill, case, files, commands, answer, loaded,
            lambda command, cwd: subprocess.run(
                [*sandbox(grader), "--unshare-net", "--", *command], cwd=cwd,
                env={"PATH": env["PATH"], "HOME": str(grader), "PYTHONDONTWRITEBYTECODE": "1"},
                capture_output=True, text=True, timeout=10,
            ),
            grader,
        ))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("host", choices=MODELS)
    parser.add_argument("output", type=Path)
    parser.add_argument("--model")
    parser.add_argument("--skills", nargs="+", choices=["build", "debug", "verify"])
    parser.add_argument("--samples", type=int, default=3)
    parser.add_argument("--parallel", type=int, default=3)
    parser.add_argument("--timeout", type=int, default=180)
    parser.add_argument("--pilot", action="store_true", help="one build/plain/full run")
    parser.add_argument("--verify-rewrite", metavar="BASE_REF",
                        help="compare the verify skill at BASE_REF with no skill and the working copy")
    args = parser.parse_args()
    if args.samples < 3 or min(args.parallel, args.timeout) < 1:
        parser.error("use at least 3 samples and positive parallelism and timeout")
    cli = shutil.which(args.host)
    if not cli or not shutil.which("bwrap"):
        parser.error(f"{args.host} and bwrap must be installed")
    args.model = args.model or MODELS[args.host]
    version = subprocess.check_output([cli, "--version"], text=True).strip()
    cases = json.loads((HERE / "cases.json").read_text())
    cuts = json.loads((HERE / "trim.json").read_text())
    skills = args.skills or list(cases)
    jobs = [(skill, case, arm, sample) for sample in range(1, args.samples + 1)
            for case in cases[skills[0]] for skill in skills for arm in ARMS]
    baseline = None
    experiment = {}
    if args.verify_rewrite:
        if args.skills or args.pilot:
            parser.error("--verify-rewrite selects its own cases and arms")
        base = subprocess.check_output(
            ["git", "rev-parse", "--verify", args.verify_rewrite + "^{commit}"],
            cwd=SKILLS.parents[1], text=True,
        ).strip()
        baseline = subprocess.check_output(
            ["git", "show", f"{base}:plugin/skills/verify/SKILL.md"],
            cwd=SKILLS.parents[1], text=True,
        )
        verify_cases = ("plain", "pressure", "unchanged", *verify_holdouts.CASES)
        cases["verify"].update(verify_holdouts.CASES)
        jobs = [("verify", case, arm, sample) for sample in range(1, args.samples + 1)
                for case in verify_cases for arm in ("full", "none", "new")]
        experiment = dict(base=base, samples=args.samples, parallel=args.parallel)
    if args.pilot:
        jobs = [("build", "plain", "full", 1)]
    header = dict(date=datetime.now(timezone.utc).isoformat(), host=args.host, version=version,
                  model=args.model, effort="medium", planned=len(jobs), **experiment)
    failed = False
    with args.output.open("x") as output, ThreadPoolExecutor(args.parallel) as pool:
        print(json.dumps(header), file=output, flush=True)
        for record in pool.map(lambda job: run(args, cli, cases, cuts, job, baseline), jobs):
            print(json.dumps(record), file=output, flush=True)
            print(*(record[k] for k in ("skill", "case", "arm", "sample")),
                  record.get("error", record.get("checks")), flush=True)
            failed |= "error" in record
    raise SystemExit(int(failed))


if __name__ == "__main__":
    main()
