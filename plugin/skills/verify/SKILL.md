---
name: verify
description: Checks the evidence before a change is reported done, fixed or passing.
---

# Verify

**Before reusing evidence, compare its source digest, commit or timestamp with the files now.** Include uncommitted inputs. If they differ or you cannot establish a match, run the smallest approved check again and say why. Urgency changes nothing. If local limits prevent a rerun, report the claim as unverified.

Run `fox ready` if available and report its verdict. For `ready`, include coverage notes and inspect guessed callers. For `blocked`, fix the first `next` item. For `unproven`, run the first allowed `next` command and repeat `fox ready`. If unavailable or broken, check consumers of changed signatures, renames and removals in committed and pending changes.

Measure untested claims on the running build and check persisted state before retrying a timed-out save. Read exit codes. Quote the command and result line, and name failed or skipped checks.

Derived from: superpowers verification-before-completion; agent-skills references/definition-of-done, constraint-driven-development, browser-testing-with-devtools (MIT, see NOTICE.md).
