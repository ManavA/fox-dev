---
name: verify
description: Evidence gate before saying done, fixed or passing. Use before any completion claim, commit, PR or report, even when the last run was green and the change was tiny.
---

# Verify

A claim of done, fixed or passing needs fresh output from a command that proves it, read in this turn.

1. **Collect the project's gates** from CLAUDE.md, AGENTS.md, CONTRIBUTING or CI config, plus the test covering the change and the commands the spec's acceptance criteria name.
2. **Run each one now.** Skip a re-run only when nothing it covers changed since its last green run, and say so.
3. **Read the output**: exit code, pass and fail counts, the assertion. No output is not success.
4. **Scan the diff** (`git diff <base>...HEAD`) for deleted or skipped tests, loosened assertions, new lint or type suppressions, stubs standing in for behaviour, and swallowed errors. Justify each or remove it.
5. **Claim only what the output shows**, quoting the command and result line. If a gate fails, report it; partial success is not done.

A subagent's "tests pass" is a claim: read its diff and run its command yourself.

Derived from: superpowers verification-before-completion; agent-skills references/definition-of-done, constraint-driven-development (MIT, see NOTICE.md).
