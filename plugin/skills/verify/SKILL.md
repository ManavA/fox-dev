---
name: verify
description: Checks the evidence before a change is reported done, fixed or passing.
---

# Verify

Find out what already shows that this change works, and run only what is missing. The built-in `/verify` does a different job: it runs the app.

1. **Run `fox ready`.** It joins untouched callers, conflicts with other checkouts, stale notes and the test result stored for this exact tree. It runs no tests. Report its verdict:
   - `ready` (exit 0): say so, with the test result it names.
   - `blocked` (exit 3): something is certainly wrong. Fix it, starting with the first `next` line.
   - `unproven` (exit 5): evidence is missing. Run the first `next` command, usually `fox tests diff --run`, and then `fox ready` once more. If it stays unproven, report what is missing.
2. **Without fox-db 0.4.0**, use a result you have already read if nothing it covers changed since. Otherwise run the narrowest command that proves the claim. For a changed signature, rename or removal, account for every caller with `fox check` or repository search.
3. **For a claim no test covers** (a screen, a speed, a document), run or open the one thing that shows it.
4. **Read the output**: exit code, counts, the assertion. No output is not success. An empty result is not an error and an error is not an empty result (`rg` exits 1 for no match, 2 for a failure).

Claim only what the output shows, and quote the command and its result line. If a check fails or was not run, say that; partial success is not done.

Derived from: superpowers verification-before-completion; agent-skills references/definition-of-done, constraint-driven-development (MIT, see NOTICE.md).
