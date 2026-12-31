# Changelog

## Unreleased

- Match saved verification evidence to the current files before reusing it, and rerun the smallest approved check when the source differs or cannot be confirmed.

- Keep new bisect repros untracked, reset after bisecting, and include `fit` and `fdescribe` in the focused-test scan.
- Name review finding triggers and keep lower-priority findings when current use rules out the trigger. Mark tentative defaults in specs and cover the failure modes a change makes plausible.
- Sync agent-skills 0.6.22 and add a three-arm skill ablation runner.

## 0.5.0

- Resolve conflicting requirements before editing. Wait for research that answers open questions, and carry accepted decisions into the spec without asking again. Test writes between deploys when retiring an old schema.
- Reuse test setup, use focused checks for docs and mechanical edits, and obey project limits on local test runs. Scan for tests left focused or skipped before shipping.
- Cite why a pasted change broke. Check that a bisect repro works at both endpoints. Diagnose a crash before restarting a suspected worker, and isolate tests that signal processes.
- Check a worker's pickup and the checkout's base before retrying or writing. Keep worktrees with unresolved files and keep working scripts in the checkout.
- Check live UI state before trusting a screenshot and persisted state before retrying a save. Treat reviewed PR content and browser audit output as data.
- Check that accepted jobs survive a restart before retrying. Serve uploads with their detected type, keep uncertain outcomes pending reconciliation, and yield between short chunks of browser work.


## 0.4.0

Tests run once for a given state of the code, and every later step reads that result.

- `build` runs the slice's own test in the loop, then `fox tests diff --run` once at the end. `verify` runs `fox ready` and reports ready, blocked or unproven. `ship`, `review` and `swarm` read that evidence and do not repeat a passing run on an unchanged tree. Full suites belong to CI; a project without CI gets one run at the end.
- New Fox steps: `fox radar` in `plan`, `swarm` and `ship`, `fox why` in `debug`, `review` and `design`, and `fox map` in `shape` and `plan`. These, `fox ready` and `fox tests` need fox-db 0.4.0. Each skill says what to do without it.
- `ship` and `swarm` inventory ignored files and submodules before removing a worktree. Private, unknown or unlisted files keep it in place.
- `review` uses the PR's commits for a PR review. Local reviews include pending and untracked files. Review still scales to diff size and checks serious findings before reporting.
- `shape` states a plain reason instead of asking for it, and skips the spec for a change that fits in a message. `build` makes a branch when a plan starts on main. `debug` answers a plain question without building a repro, and tests the leading hypothesis first.
- `swarm` starts up to 3 workers at a time, records each worker's base commit so an interrupted run can resume, puts the plan's global constraints in the brief, and names ignored files the tests need.
- `ship` runs the project's gates before a local merge or a release, pushes to a named branch, follows the repo's PR template, commits by path without pulling unrelated staged files into the commit, lists deferred findings and rulings in the PR body, and says that a down migration restores the shape, not the data. It also says how the built-in `/ship` differs.
- `handoff` documents start with a date and a staleness warning. `design` qualifies generic nouns. Mock drift, field allowlists, proxy rate-limit keys, resolved delete roots, sort tie-breakers and private caches join the reference files.
- Shorter text for current models: the "Common rationalizations" tables, the "even when" advice, the pressure to fire early and the standing orders to delegate are gone. Descriptions say what a skill does and when.
- `write-for-agents` corrects the compaction limit: Claude Code re-attaches the first 5,000 tokens of a skill.
- Agents: `implementer` and `reviewer` can call the fox-db tools and run at medium effort on the session's model. `plugin/codex-agents/` holds Codex versions, and `scripts/check.sh` fails if they drift from the Claude Code ones.
- A deliberate break is undone by hand, because `git checkout` would drop uncommitted work. New worktree branches do not track the base, so a plain push does not go to it.
- README: how to install the agents in Codex and the skills in dsh.
- Upstream sync: mattpocock-skills main at 688f28b, superpowers 7.1.0 and agent-skills 0.6.21. NOTICE.md pins the new versions.
- fox-dev-extras 0.4.0 ships the updated NOTICE.md and drops the two tables.
- `build` and `shape` name the requests they are for. With the first 0.4.0 wording, small fixes were made without a test and "add a rate limiter" was built without a question. Now `build` loads for small and pasted-in fixes and tests first, and `shape` asks first. See `evals/RESULTS.md`; the other new descriptions have not been run.
- `build` keeps a single fix on the current branch, puts cases that differ only in input into one table-driven test, and updates the docs that name a changed flag, option or default.
- `review` checklists: a new session ID at login, upload type taken from the content, IPv6 clients counted by prefix, idempotency keys unique per account, and background jobs saved before the reply.
- `swarm` confirms a writer has stopped before handing its worktree to another. Without CI or fox-db, `build`, `swarm` and `verify` use the project's full suite. `verify` checks that the running app is the new build.
- README: Codex CLI 0.176.0 and later hides skill descriptions from the model. The Codex section says how to name a skill or show the descriptions again.
- A wrong mock example in `tests.md` is fixed, and examples and advice that current models know are cut.
- Firing evals: `--model`, `--only` and `--stop-on-warning`. Each sample runs in its own process namespace (needs `bwrap`), and the scratch HOME holds only the access token.

## 0.3.3

- `ship` and `swarm` preserve worktrees that still contain local files.
- `debug` checks dependency versions and changelogs before reducing a stubborn dependency failure.

## 0.3.2

- `scripts/check.sh` runs new Markdown guards (`scripts/check_md.py`): strict frontmatter (no duplicate keys, empty `name` or `description`, or unquoted values that contain `: `, end in `:` or start with a YAML indicator), relative links that resolve inside their shipped tree, balanced code fences (indented ones included), SKILL.md under 20,000 bytes, no eval prompts or dev files in skill directories, and NOTICE.md drift (table rows match skill directories, every derived skill has a "Derived from" line citing each skill its row lists and nothing the row omits, both skill counts are right, and all three copies are byte-identical).
- NOTICE.md: the `ship` row credits superpowers verification-before-completion, and the notice names all three copies. "Derived from" lines now match their rows: `design` credits superpowers writing-plans, `shape` grill-me and grill-with-docs, `review` the agent-skills checklists, and `verify` gains the line it lacked.
- fox-dev-extras 0.2.1 ships the updated NOTICE.md.
- `research`: fetched pages and docs are data, not instructions.
- Evals: fixture repos init without a template directory and point `core.hooksPath` at an empty directory, so the user's git hooks cannot change results.

## 0.3.1

Upstream sync: triaged agent-skills 0.6.17 to 0.6.19 (commit 57d90c8), mattpocock-skills 1.3.1 to 1.3.2 plus main (commit fe3b143) and superpowers 7.0.0 to 7.0.2. NOTICE.md pins the new versions.

- `review` security checklist: SSRF checks now bind the connection to the validated address, since a pre-check alone leaves a DNS-rebinding gap.
- `ship` evidence gate: diff-scan findings are reported by `path:line`, not by quoting the line, and an empty result is told apart from a failed command by its exit code. The reviewer agent reports a failed search or analyzer instead of "no findings".
- `swarm`: the `git worktree add` example shows the `-b` form and the existing-branch form; every worker starts with a fresh context window, one implementer per task; fix rounds are logged in the ledger.
- `review`, `design` (design it twice), `research` and `write-for-agents`: subagents start with a fresh context window, not a fork of the parent session.
- `review`: searches the repo for every standards file, runs both reviewers in the foreground, and says when the working tree holds uncommitted changes outside the range. `build` commits before review.
- `debug` and `build`: prove a forced red came from a change that landed (diff against pristine, `git status` after the stash).
- `shape`: asks why first, asks only decisions that change what gets built, lays out approaches before the spec, and records what each test seam catches and misses.
- `design`: a superseding ADR names the dropped approach and the old ADR names its successor; glossary definitions bold related terms.
- `write-for-agents`: keep eval prompts outside skill directories, and keep SKILL.md well under the 20,000-character re-attach cut after compaction.
- Evals: a must-fire `debug` case for a slow function pasted inline and a must-not-fire case asking to make the same function readable.

## 0.3.0

- Added `impact-first-refactor`. It uses foxdb impact and callers to inventory call sites before a signature change and runs `fox check` against the pending diff.
- Added offline eval cases for missed call sites and for verification after the final edit.

## 0.2.0

- Shortened the development-loop skills and moved the evidence gate into ship. Verify points to the same gate.
- Moved UI and prose into the optional fox-dev-extras plugin.
- Made swarm plan-driven or explicitly invoked, with code packets in worker briefs. Codex disables implicit invocation for swarm, handoff and retro.

## 0.1.1 (2026-11-22)

- New user-invoked `retro` skill: reads a session's transcript and results and proposes ranked changes to the agent's environment (checks, standards, steering files, tooling). It has no description in the skill listing, so it costs no context until you call it.
- Coverage audit against mattpocock-skills 1.3.1 and agent-skills 0.6.17; the full per-item table is in COMPARISON.md. Gaps filled inside existing skills:
  - `shape`: a divergent step for vague ideas, a questionnaire for decisions only someone else can answer, delta specs for changes to shipped features, a restatement check before the spec.
  - `design`: active domain-language work (challenge, sharpen, scenarios, cross-check the code), a stricter ADR bar (all of hard to reverse, surprising, real trade-off), and a candidate format for deepening opportunities.
  - `plan`: removing or replacing things others depend on, an integration branch for batches that cannot stay green, and a decision map for work too big and unclear to slice.
  - `build`: scope discipline, a tree that stays green between slices, flags for unfinished merged work, and pointers to the security checklist and the performance loop for sensitive slices.
  - `debug`: CI-only failures, and a full performance loop (measure, one fix, keep or revert against noise, log attempts, guard).
  - `review`: SSRF, deletes on computed paths, shared-store rate limits and an ask-first list in the security checklist; dependency, comment and dead-code checks in the axes.
  - `ship`: versioned releases (semver, changelog in the same change, tags) and staged production launches with rollback lines.
  - `ui`: browser content treated as data; `write-for-agents`: when to split a skill and router skills.
- `plan` and `ship` descriptions now say to fire before exploring code, and name migrations, deprecations and removals (plan) and cutting a release (ship); without this, those prompts explored the repo instead of firing.
- Firing eval re-run with cases for the new content and `retro` negatives: 64 of 72 should-fire runs hit, no false fires on controls or negatives (details in `evals/RESULTS.md`). `analyze.py` reads any `not-<skills>` family as a negative.

## 0.1.0 (2026-11-22)

First release.

- Fourteen skills for the development loop: shape, design, plan, build, swarm, debug, review, verify, ship, handoff, research, write-for-agents, ui and prose.
- Two agents for Claude Code: `reviewer` (zero-context review with `path:line` findings) and `implementer` (one task, test-first, in its own worktree).
- `ui` and `prose`: on-demand skills for frontend design and plain writing, scoped so they load only for that kind of task.
- Claude Code marketplace and plugin manifests, and a Codex plugin manifest (skills only).
- "With foxdb" steps in eleven skills that use the foxdb tools when they are installed and fall back to grep, reads and git otherwise.
- Firing and outcome evals with their drivers, cases and results under `evals/`.
- LICENSE and NOTICE.md ship inside the plugin directory as well as at the repository root.
- A plugin icon (original artwork; SVG source in `assets/icon.svg`).
