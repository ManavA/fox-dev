---
name: build
description: Builds a feature, bug fix or behavior change test-first. Use when code should change.
---

# Build

Implement in vertical slices, each proven by a test you watched fail and then pass.

## 1. Set up

- **Find the repo's own commands and test policy**: build, single test, full suite, lint, typecheck, and which of them CI runs. Read CLAUDE.md/AGENTS.md, package scripts, Makefile and CI config.
- Starting a plan on `main` or `master`: create a branch before the first edit, without asking, and name it in your report. Stay on main when the user or the project's rules say so.
- Working from a plan: keep a ledger beside it, one line per task done and one `Ruling: <decision> - <why>` per conflict you decided.

## 2. Each slice

1. Write one test at the agreed seam. Run it and check it fails for the expected reason, not an import error.
2. Write the least code that passes. Run that test again.
3. Commit when the repo's rules allow. Refactor only once green.

If the code came first, keep it. Write its test, then break the line under test once to show the test can fail, and restore it.

Touch only what the slice needs, and report failures that were there before you. For a bug, the first test reproduces the user's symptom; if the cause is unclear, call the Skill tool with `fox-dev:debug`. Before code that handles untrusted input, auth, secrets or computed delete paths, read [security.md](../review/security.md). Test examples: [tests.md](tests.md), [mocking.md](mocking.md).

When behavior spans several modules, `fox context "<your question>"` finds the code; for a shared API, `fox_graph target=<symbol> rel=impact` lists its consumers. Verify the cited lines before editing.

## 3. Stop conditions

Work task after task without asking "should I continue?". Stop and ask only for: an irreversible or destructive operation, a security-sensitive action, a push, merge to a shared branch or publish, or a plan so broken every path is a guess.

## 4. Finish

Tests run once for a given state of the code; every later step reads that result.

1. After the last slice, run `fox tests diff --run` once (add `--base <base>` when the slices are committed). It runs only the tests that reach the change, under a CPU and memory cap, and stores the result for this exact tree. A commit keeps the result; an edit voids it. Exit 0 means they passed; a timeout or "nothing ran" is not a pass.
2. The full suite belongs to CI. A project without CI gets it once, here, with no other heavy command running. The repo's test policy overrides both; report any suite you deferred and where it will run.
3. Run lint and typecheck once.

Without fox-db 0.4.0, search the repo for consumers and run the test files that cover the changed code once.

Done when every acceptance criterion holds with a test seen failing then passing, and the work is committed if the repo's rules allow. For a multi-file or plan-driven change call the Skill tool with `fox-dev:review`, then `fox-dev:ship`; a single slice goes straight to `fox-dev:ship`.

Derived from: mattpocock-skills tdd, implement; superpowers test-driven-development, executing-plans; agent-skills test-driven-development, incremental-implementation (MIT, see NOTICE.md).
