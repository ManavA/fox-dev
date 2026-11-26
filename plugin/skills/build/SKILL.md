---
name: build
description: "Test-first implementation: failing test, watch it fail, minimal code, commit per slice. Use when implementing a task or plan, fixing a bug, adding tests or changing behaviour, even when the code is pasted inline and the fix looks obvious."
---

# Build

Implement in vertical slices, each proven by a test you watched fail and then pass.

## 0. Set up

- **Find the repo's own commands**: build, single test, full suite, lint, typecheck. Read CLAUDE.md/AGENTS.md, package scripts, Makefile and CI config, and use those.
- Run the relevant tests once before changing anything. Report pre-existing failures; do not fix them silently.
- Working from a plan: keep a ledger beside it, one line per task done and one `Ruling: <decision> - <why>` per conflict you decided.

## 1. Each slice

1. Write one test at the agreed seam. Run it and check it fails for the expected reason, not an import error.
2. Write the least code that passes. Run the test, then the nearby suite.
3. Commit when the repo's rules allow. Refactor only once green.

Touch only what the slice needs. For a bug, the first test reproduces the user's symptom; if the cause is unclear, call the Skill tool with `fox-dev:debug`. Before code that handles untrusted input, auth, secrets or computed delete paths, read [security.md](../review/security.md). Test examples: [tests.md](tests.md), [mocking.md](mocking.md).

## 2. Code came first? Prove the test

If the implementation already exists (you wrote it early, the user pasted it, a subagent did), keep it and:

1. Write the test against the intended behaviour.
2. Stash or revert just the implementation (`git stash push <paths>`), run the test and record the failure.
3. Restore the implementation and show the test passes.

A test never seen failing is not evidence.

## 3. Stop conditions

Work task after task without asking "should I continue?". Stop and ask only for: an irreversible or destructive operation, a security-sensitive action, a push, merge to a shared branch or publish, or a plan so broken every path is a guess.

## 4. Finish

Done when every acceptance criterion holds with a test seen failing then passing, and the repo's gates are green. Then call the Skill tool with `fox-dev:review`, then `fox-dev:ship`.

## With fox-db (when the `fox_*` tools are listed)

- Before changing a signature, `fox_graph target=<symbol> rel=callers`; done means every caller row is updated, tested or ruled unaffected.

Derived from: mattpocock-skills tdd, implement; superpowers test-driven-development, executing-plans; agent-skills test-driven-development, incremental-implementation (MIT, see NOTICE.md).
