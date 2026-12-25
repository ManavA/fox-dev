---
name: swarm
description: Runs a plan's independent tasks in parallel, one writer per change. Reached from fox-dev:plan or by /fox-dev:swarm.
disable-model-invocation: true
---

# Swarm

Parallel execution with lean workers. The main session stays the **orchestrator**: it dispatches, merges and judges; workers implement or review one thing each. One agent often beats several on the same work, so fan out only when the plan shows real independence.

## 0. Is it worth fanning out?

Fan out only when **2 or more tasks are independent**: no blocking edge between them, disjoint files, no shared mutable resource (same database, port, fixture). Otherwise call the Skill tool with `fox-dev:build` and work inline. Related failures (one may cause the others) are investigated together first, not split.

## 1. Isolate

- **Exactly one writer per working tree.** Each implementer gets its own git worktree: `git worktree add -b <branch> <path> <base>` under an ignored directory (for a branch that already exists: `git worktree add <path> <branch>`), or a native tool such as the Agent tool's `isolation: "worktree"`.
- Record the base commit each worker starts from, and compare it with `git rev-parse HEAD` in the new worktree. A native worktree can start from the remote default branch and miss a plan you just committed; in Claude Code, `worktree.baseRef: "head"` changes that. If it is behind, `git merge --ff-only <base>`; if it diverged, make the worktree with git instead.
- Check you are not already inside a linked worktree before creating one (`git rev-parse --git-dir` vs `--git-common-dir`).
- A fresh worktree lacks ignored files. Copy in the fixtures and config the task's tests need, or name them in the brief.

## 2. Brief with pointers

Write each brief from [brief.md](brief.md). A brief is **pointers plus a code packet**: the spec and plan paths, the task id, the plan's global constraints, the files, the interfaces it consumes and produces, the test command, what to return, and the `Packet:` rows for the symbols it touches. The worker reads the rest itself.

Use the plugin's agents:

- `fox-dev:implementer` for one task, test-first, in its worktree.
- `fox-dev:reviewer` for a read-only review with zero prior context.

Start every worker with a fresh context window, never a fork of this session. Use a new implementer for each task. Dispatch all frontier tasks in one message so they run concurrently. Both agents run on the session's model at medium effort; override that for a task that is purely mechanical or needs hard judgement.

## 3. Handle each report

Workers report one of: DONE, DONE_WITH_CONCERNS, NEEDS_CONTEXT, BLOCKED.

- **Judge the claim by the diff and the quoted output**, not the summary. Run the task's test command only when the output is missing or the diff changed after it.
- NEEDS_CONTEXT: supply the pointer and resume the same worker.
- BLOCKED: change something (context, task split, model) before retrying; never resend the same brief unchanged.

## 4. Review, then merge

1. Per task, dispatch a `fox-dev:reviewer` with the brief, the task's acceptance criteria, the diff range and the worker's test output. Give it the code, never your conclusion.
2. Fix loop: send the findings back to the same implementer and log each round in the ledger (`T<N>: fix round <R>/3`). After round 3, re-dispatch on a stronger model or take it inline. Read the count from the ledger, not from memory.
3. Before each merge, run `fox radar <branch>` from the integration branch. It finds work that Git merges cleanly but that breaks the code. Resolve certain conflicts (exit 3) first.
4. Merge the approved branch into the integration branch, run the affected tests once (`fox tests diff --run --base <commit before the merge>`), and recompute the frontier. Dispatch newly unblocked tasks.

## 5. Finish

After the last merge, run one **whole-branch review** (call the Skill tool with `fox-dev:review`), then one fix pass. The full suite belongs to CI; without CI, run it once here, alone. Then call the Skill tool with `fox-dev:ship`, which reads the evidence. Remove worktrees you created by [ship's rule](../ship/SKILL.md#remove-a-worktree).

Done when every task is merged, the integration branch is green, the final review has no open Critical or Required findings, and you have reported any worktree left in place.

## Rulings and stops

Same as `build`: decide conflicts and record `Ruling:` lines. Stop only for destructive or irreversible steps, security-sensitive actions, pushes or publishes, or a plan too broken to follow.

## With the fox CLI

- `fox packet "<task>"` gives the `Packet:` rows for each brief.
- `fox tests` runs one at a time per machine, so parallel workers do not overload it.
- `fox dispatch --writer` holds one writer lease per repo, `--reviewer` for reviewers; `fox wait` blocks on them; `fox swarm run plan.toml` runs a whole plan with a review panel.

`fox radar` and `fox tests` need fox-db 0.4.0. Without them, compare the branches' changed files and shared symbols before a merge, run only the test files that cover it, and let one worker at a time run a heavy command.

Derived from: superpowers subagent-driven-development, dispatching-parallel-agents, using-git-worktrees; mattpocock-skills implement-spec; agent-skills references/orchestration-patterns (MIT, see NOTICE.md).
