---
name: review
description: Reviews a diff, branch or PR against its spec and repo standards. Handles review feedback.
---

# Review

This skill checks Spec, Standards and Blast radius. The bug hunt belongs to the built-in `/code-review`, and vulnerabilities in a sensitive diff to `/security-review`.

## Reviewing a change

1. **Pin the range.** Use the base the user gave, else the merge-base with the default branch, and say so. The change is `git diff --merge-base <base>`, which includes uncommitted work, plus the untracked files (`git ls-files --others --exclude-standard`). List commits with `git log <base>..HEAD --oneline`. Check the base resolves and the change is non-empty.
2. **Gather inputs.**
   - Spec: a path the user gave, issue refs in commits, or a spec/plan under `docs/`; else "no spec".
   - Standards: every file in the repo that documents how code should be written (CLAUDE.md, AGENTS.md, CONTRIBUTING, CODING_STANDARDS, style guides under `docs/`), plus lint and format config and [axes.md](axes.md).
   - Blast radius: callers and consumers of every changed public symbol, config key, schema, flag or format.
   - Tests: the result that already exists for this tree, from `fox ready` or CI. Do not repeat a passing run on an unchanged tree.
3. **Review**, in proportion to the size:
   - under about 100 changed lines, yourself;
   - above that, one `fox-dev:reviewer` agent for both parts below;
   - with a spec, or past about 1,000 lines, two agents in one message, one per part.

   The parts:
   - **Spec**: missing or partial requirements, scope creep, requirements implemented wrongly, quoting the spec line.
   - **Standards and blast radius**: breaches of documented rules (file and rule), smells as judgement calls, affected callers or docs not updated, tests that skip the public seam or pass without the change.

   Give each agent a fresh context window, both diff commands, the commits and the inputs, never your conclusions. Wait for its report. Findings read `path:line - severity - issue - fix`, with severity Critical, Required, Optional or Nit. For sensitive diffs add [security.md](security.md), [performance.md](performance.md) or [a11y.md](a11y.md).
4. **Report** `## Spec` and `## Standards and blast radius` separately, then one line with the worst issue in each. Tell the user to run `/code-review` on the same range for bugs.

Before an irreversible step (migration, deletion, public API change), have one fresh reviewer argue against it with only the artifact and the requirement.

## With fox-db

- `fox_graph target=<symbol> rel=impact` lists consumers of a public interface. Check the call sites against the pinned range.
- `fox why <symbol>` (0.4.0) shows why code exists before you ask for its removal.

Without it, use repository search, `git log` and `git blame`; they also cover deleted code and non-code consumers.

## Receiving feedback

Read all of it first. Check each item against the code; push back with a cited reason when it is wrong. List the callers of each contract before you edit it. Fix Critical, then Required, with a test where behaviour changes. When all fixes are in, run the tests they touch once (`fox tests diff --run`, or those test files). Reply with what changed or why not.

Derived from: mattpocock-skills code-review; superpowers requesting-code-review, receiving-code-review; agent-skills code-review-and-quality, code-simplification, doubt-driven-development, security-and-hardening, references/security-checklist, performance-checklist, accessibility-checklist (MIT, see NOTICE.md).
