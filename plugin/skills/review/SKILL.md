---
name: review
description: Review a diff, branch or PR against the spec and repo standards. Handle review feedback.
---

# Review

This skill checks Spec, Standards and Blast radius. The line-level bug hunt belongs to the built-in `/code-review`.

## Reviewing a change

1. **Pin the range.** Use the base the user gave, else the merge-base with the default branch, and say so. Capture `git diff <base>...HEAD` and `git log <base>..HEAD --oneline`; check the diff is non-empty.
2. **Gather inputs.** Spec: a path the user gave, issue refs in commits, or a spec/plan under `docs/`; else "no spec". Standards: CLAUDE.md, AGENTS.md, CONTRIBUTING, lint and format config, plus [axes.md](axes.md). Blast radius: callers and consumers of every changed public symbol, config key, schema, flag or format.
   For changed symbols in the pinned diff, use `fox_find q=<symbol>` to disambiguate and `fox_graph target=<symbol> rel=impact` to trace consumers before briefing reviewers or making edits. Confirm relevant hits against the pinned range. Use git and repo search for missing symbols, deleted code and non-code consumers. If the `fox` CLI is available, `fox pack <spec.md>` can supply cited code outlines and `fox drift` can flag stale docs.
3. **Dispatch two `fox-dev:reviewer` agents in one message**, giving each the diff command, commits and inputs, never your conclusions:
   - **Spec**: missing or partial requirements, scope creep, requirements implemented wrongly, quoting the spec line.
   - **Standards and blast radius**: breaches of documented rules (file and rule), smells as judgement calls, affected callers or docs not updated, tests that skip the public seam or pass without the change.

   Each returns `path:line - severity - issue - fix` under 400 words. Severities: Critical, Required, Optional, Nit. For sensitive diffs add [security.md](security.md), [performance.md](performance.md) or [a11y.md](a11y.md).
4. **Report** `## Spec` and `## Standards and blast radius` separately, then one line with the worst issue per axis. Tell the user to run `/code-review` on the same range for bugs.

Before an irreversible step (migration, deletion, public API change), have one fresh reviewer argue against it with only the artifact and the requirement.

## Receiving feedback

Read all of it first. Check each item against the code; push back with a cited reason when it is wrong. Trace impact before editing each affected contract using the same lookup above. Fix Critical, then Required, with a test where behaviour changes, and re-run the suite. Reply with what changed or why not.

Derived from: mattpocock-skills code-review; superpowers requesting-code-review, receiving-code-review; agent-skills code-review-and-quality, code-simplification, doubt-driven-development, security-and-hardening (MIT, see NOTICE.md).
