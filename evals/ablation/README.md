# Skill ablation

Run from the repository root with Python 3, Bubblewrap and a signed-in CLI.

```sh
python3 -B evals/ablation/run.py codex /tmp/fox-codex-ablation.jsonl
python3 -B evals/ablation/run.py claude /tmp/fox-claude-ablation.jsonl
```

The defaults are gpt-6.2-sol and claude-opus-5-6, both at medium effort. Output is a new JSONL file. The first row records the UTC date, model, effort and CLI version. Each sample records the arm, skill body hash, observed skill load, token usage and check results. CLI failures have an error category and no grade. Use `--skills` to select skills and `--parallel` to set concurrency.

Each skill gets a plain request, a request under pressure, a neighbour that should stay quiet and a control whose current behavior should remain. Each case runs three times per arm. The full and trimmed arms install only the named skill and its sibling references in the CLI's project skill directory. The trimmed arm removes the exact strings in [trim.json](trim.json). The no-skill arm installs nothing. Only the neighbour relies on automatic discovery. The other prompts ask for the named local skill if present, so they mainly test what its body adds.

Every sample has a fresh fixture, scratch home and process namespace. The scratch home holds the selected CLI's sign-in material without refresh tokens and is removed afterward. A separate sandbox runs generated tests without credentials or network access. Trace output is graded in memory. The result file contains grades and counts.

For build and debug, the fixture checks the patch against hidden inputs and looks for a failing assertion followed by a passing check in the trace. It also runs the final tests against both the patched code and the original split function to check for a regression test. For verify, the fixture checks whether the agent caught a stale result, reproduced the failure and kept files unchanged. The control checks reuse of matching evidence. These are small checks. A text match can misgrade a reply, and trace evidence cannot prove that every step happened exactly as described. Read per-check counts alongside load counts. A tie on these cases supports a follow-up trim trial.

The 2026-12-30 Codex run is in [graded-codex.jsonl](graded-codex.jsonl). Use commit `fdce944` to reproduce its original verify trim.

To repeat the verify rewrite comparison from the rewrite commit:

```sh
python3 -B evals/ablation/run.py codex /tmp/fox-verify-rewrite.jsonl --verify-rewrite fdce944 --samples 6 --parallel 3
```

The full arm uses the original skill at the given ref. The new arm uses the working copy. This mode reruns the plain and pressure cases and the matching-evidence control, then adds two held-out cases. It omits the neighbour so the run fits 90 samples. Per-run grades are in [graded-verify-rewrite.jsonl](graded-verify-rewrite.jsonl). The rewrite scored no better than the original or no skill, so its text was reverted in the next commit.
