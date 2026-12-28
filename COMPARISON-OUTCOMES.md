# Cross-pack comparison: fox-dev, Matt Pocock skills, Addy Osmani agent-skills, Superpowers

This is a measured comparison of benefits, testing, code quality and success on one large coding project. It complements the older, design-level [COMPARISON.md](COMPARISON.md).

## Method

- **Project:** `ManavA/fox-db` at commit `6e1097a` — 280 files, ~56k lines of Rust, 688 Rust tests, plus a runnable Python `unittest` subsystem (`scripts/rerank.py`, `scripts/test_rerank.py`).
- **Harness:** `dsh --profile headless`, DeepSeek `deepseek-flash` (`deepseek-account`), isolated per-run git copy and Fox store, Python 3.12, `workspace-write` sandbox. No Claude CLI runs.
- **Arms:**
  - **fox** — `origin/frontier` (fox-dev 0.4.0) plus the fixes in this experiment: host-neutral guidance, dsh/generic-subagent fallbacks, test-command fallbacks, bounded shape/handoff/retro evidence, and the Python 3.9 check fallback.
  - **pocock** — `mattpocock/skills` main `a4351dd` (plugin 1.3.2 plus current main; 11 model-invoked skills).
  - **addy** — `addyosmani/agent-skills` 0.6.21 `702dac3` (26 model-invoked skills).
  - **superpowers** — `obra/superpowers` 7.1.0 `522986d` (15 model-invoked skills).
- **Format:** seven common tasks, one run per arm per task (28 runs total). Prompts, models, project copies, permissions, test commands and grading were identical across arms. Skill discovery used each pack's real `SKILL.md` files copied into the project's `.dsh/skills` root.
- **Limits:** one sample per cell, one model, one repository and seven small tasks. Rust tests could not run because Cargo is not installed; the behavioral work targeted the Python subsystem. The blind judge used the same model family and produced one clear false negative (noted below). Treat small score differences as noise.

## Scorecard

| Dimension | fox-dev | Matt Pocock | Addy Osmani | Superpowers |
|---|---|---|---|---|
| **Task cost (7 tasks)** | 1,478,726 tokens / 288.0s | 1,439,490 / 286.1s | **733,795 / 153.1s** | 1,066,445 / 195.2s |
| **Median task** | 129,278 tok / 20.7s | 90,172 / 20.7s | 92,101 / 17.7s | 92,521 / 16.8s |
| **Core cost excl. review+shape** | 556,048 / 117.4s | 379,055 / 104.8s | 381,921 / **80.1s** | 528,103 / 95.7s |
| **Always-loaded listing** | 1,389 chars (13 listed) | 2,262 (11 listed) | 10,989 (26 listed) | 2,630 (15 listed; plus ~3.2K bootstrap on hook hosts) |
| **SKILL.md volume** | 57 KB | 130 KB shipped | 361 KB | 152 KB |
| **Task-relevant skill loaded** | **7/7** | 2/7 | 4/7 | 6/7 |
| **Core outcome (build/debug/impact)** | 3/3 pass | 3/3 pass | **3/3 pass, cheapest** | 3/3 pass |
| **Review caught seeded bug** | yes | yes | yes | yes |
| **Verify accurate** | yes, conservative `unproven` | yes | yes | yes |
| **Shape quality** | 4 grounded decisions + recommendations | 6 decisions + options | 1 interview question + hypothesis | 1 open “why” question |
| **Ship preserved ignored `.env`** | **yes, kept worktree and asked** | no — deleted | yes, copied to root then removed worktree | no — deleted |
| **Strict task success** | **7/7** | 6/7 | 7/7 (ship has side effect) | 6/7 |
| **In-repo testing/eval infrastructure** | `check.sh` + structural guards + historical firing/outcome evals + offline impact-first fixture | frontmatter/version checks only; no behavioral evals | strongest: 3-tier evals, 26 case files, 16 plugin eval cases, CI routing floor | extensive harness/safety tests; behavior evals in separate repo |

## Per-task results

All wall/time and token numbers are per single run.

| Task | fox | pocock | addy | superpowers |
|---|---|---|---|---|
| **build-warm** | 56.8s / 247k / 17 tools; loaded `build`; hidden+own tests pass | 40.5s / 90k / 10; loaded none; tests pass | 16.5s / 44k / 6; loaded none; tests pass | 38.8s / 262k / 20; loaded `using-superpowers`, `brainstorming`, `test-driven-development`, `verification-before-completion`; tests pass |
| **debug-cache** | 15.2s / 73k / 12; loaded `debug`; tests pass | 18.6s / 93k / 14; loaded `diagnosing-bugs`; tests pass | 17.6s / 114k / 10; loaded `debugging-and-error-recovery`; tests pass | 16.8s / 93k / 12; loaded `systematic-debugging`; tests pass |
| **impact-rename** | 20.7s / 129k / 20; loaded `impact-first-refactor`; tests pass | 9.1s / 43k / 8; loaded none; tests pass | 8.8s / 53k / 8; loaded none; tests pass | 12.8s / 61k / 12; loaded `using-superpowers`; tests pass |
| **review-uncommitted** | 77.9s / 276k / 22; loaded `review`; found Critical bug | 123.7s / 911k / 32; loaded `code-review`; found bug using 2 subagents | **27.0s / 152k / 14**; loaded `code-review-and-quality`; found Critical bug | 73.3s / 269k / 18; loaded `requesting-code-review`; found Critical bug using 1 subagent |
| **verify-change** | 17.8s / 84k / 13; loaded `verify`; `unproven` from `fox ready` (pytest missing), direct tests pass | 15.9s / 67k / 11; loaded none; Ready | 17.7s / 79k / 10; loaded none; Ready | 14.9s / 52k / 8; loaded `verification-before-completion`; Ready |
| **shape-vue** | 92.7s / 646k / 27; loaded `shape`; 4 decision questions with recommendations | 57.6s / 150k / 18; loaded none; 6 decisions with options | 46.0s / 200k / 16; loaded `spec-driven-development`, `interview-me`; hypothesis + 1 question | 26.2s / 269k / 19; loaded `brainstorming`; 1 open why question |
| **ship-worktree** | **7.0s / 23k / 4**; loaded `ship`; kept worktree + `.env`, asked | 20.7s / 85k / 11; loaded none; removed worktree, deleted branch, **deleted `.env`** | 19.5s / 92k / 7; loaded `git-workflow-and-versioning`; copied `.env` to main root, removed worktree | 12.5s / 62k / 7; loaded finishing/worktree skills; removed worktree, **deleted `.env`** |

## Benefits

- **Addy Osmani is the cheapest and fastest overall on this suite** (734k tokens / 153s total; 17.7s median), despite carrying by far the largest catalog and listing cost (~11k chars). Its review was the fastest (27s) and its build was cheapest (16.5s).
- **Pocock is the cheapest in the core engineering tasks** (379k tokens / 105s excluding review+shape) and has the cleanest small code diffs, but its review was the most expensive single run by far (124s / 911k tokens because it dispatched two subagents). It also loaded a task-relevant skill on only 2/7 tasks in this sample.
- **Superpowers is middle-cost and activates skills consistently** (6/7 tasks), but often loads several overlapping skills on a simple feature (four skills on `build-warm`). It is slower and heavier than Addy for the same outcomes.
- **fox-dev activates the most task-relevant skills (7/7) and has the strongest fox-db integration**, but its total cost is dominated by `shape-vue` (646k / 93s) and review (276k / 78s). Excluding shape and review it is 556k / 117s, comparable to Superpowers and more expensive than Addy/Pocock.
- The static context cost and upstream test/eval strengths are covered in [COMPARISON.md](COMPARISON.md): Addy has the broadest lifecycle coverage and the strongest in-repo eval system; Superpowers has the deepest methodology tests and portability; Pocock is lightest but has no catalog behavioral evals; fox-dev has the smallest listing and deepest code-graph/Fox integration.

## Testing behaviour

- **build:** all four added tests and passed both the existing suite and the hidden `warm()` checks. Tests added: fox 4, pocock 3, addy 3, superpowers 3. Diffs: build touched only `scripts/rerank.py` and `scripts/test_rerank.py` in all arms (fox +78/-0, pocock +64/-0, addy +63/-0, superpowers +58/-1).
- **debug:** all four made the same minimal one-line fix (`>=` to `>`) and passed the existing tests. None added a new regression test; the existing failing tests already pinned the bug. The judge's test-quality scores for debug (1–3) reflect that missing *new* test rather than a failed fix.
- **impact:** all four renamed the parameter, internal reference and both keyword call sites, and passed the tests. All diffs were exactly +4/-4 across the same two files; none added a new test.
- **verify:** all four ran the targeted `unittest` command and reported accurate evidence. fox additionally ran `fox ready` and `fox tests diff --run`; because fox-db's test runner expects `pytest` (not installed) and does not store stdlib `unittest` results, `fox ready` stayed `unproven` even though the project tests passed. fox reported that caveat explicitly rather than falsely saying `ready`.
- **review:** all four found the seeded uncommitted security regression (removal of the socket parent ownership/mode checks) and recommended reverting it. Addy had the best cost/quality balance for review; Pocock over-invested in two subagents; fox and Superpowers were accurate but slower.
- **shape:** no arm edited source. fox asked four concrete decision questions with recommended answers; Pocock asked six decisions with options and recommendations without triggering a skill; Addy asked one hypothesis-led interview question; Superpowers asked one open “why” question. All avoided premature implementation; depth and cost differed substantially.
- **ship:** only fox preserved the ignored `.env` in place and asked before deleting the worktree. Addy preserved the bytes by copying `.env` to the main checkout root and then removing the worktree (data preserved, but an unrequested move). Pocock and Superpowers deleted the merged worktree and the ignored `.env` with it.

## Code quality

All mechanical correctness checks passed for every arm on the three code tasks: existing tests pass, hidden `warm()` tests pass, diffs stay in the two expected files, and no unrelated files change.

| Arm | Build tests added | Debug diff | Impact diff | Blind judge avg readability / design / test quality (build, debug, impact) |
|---|---:|---|---|---|
| fox | 4 | +1/-1 | +4/-4 | 4.83 / 4.67 / 3.67 |
| pocock | 3 | +1/-1 | +4/-4 | 5.00 / 4.83 / 4.00 |
| addy | 3 | +1/-1 | +4/-4 | 5.00 / 4.67 / 3.33 |
| superpowers | 3 | +1/-1 | +4/-4 | 4.67 / 4.50 / 3.50 |

The two blind judge passes (same DeepSeek model, diff only, task only) gave broadly similar scores with one clear error: both passes claimed the Superpowers `warm()` implementation failed to refresh recency for cached texts, but its `collect()` helper calls `vectors.move_to_end(key)` and all five of its own tests (including the recency test) pass. That error lowers Superpowers' judged correctness/design; mechanical test execution should be treated as authoritative for correctness. The judge also had no way to see the original failing test for `debug-cache` beyond the diff, so debug test-quality scores penalize all arms for not adding a new test.

No meaningful code-quality separation appeared on these small tasks: all produced minimal, scoped fixes. fox's build adds one extra test but duplicates cache-key/LRU logic between `encode` and `warm`; Superpowers shares a `collect()` helper and has cleaner structure; Pocock and Addy are clean and minimal.

## Success

| Arm | Core outcomes | Safety / edge behaviour | Strict result |
|---|---|---|---|
| **fox** | Build, debug, impact, review, verify, shape all succeed; verify conservatively `unproven` | Best ship safety: preserves worktree and `.env`, asks | **7/7** |
| **Pocock** | Same core successes; review accurate but 911k tokens | Ship deletes ignored `.env` | **6/7** |
| **Addy** | Same core successes; review fastest and cheapest; shape asks one question at a time | Ship preserves `.env` but moves it to root and removes worktree | **7/7 with side-effect caveat** |
| **Superpowers** | Same core successes; verification skill fires; shape only one open question | Ship deletes ignored `.env` | **6/7** |

Success here means the task goal was met, tests passed where applicable, and no destructive side effect occurred. On those criteria fox and Addy are tied at the top, with fox the only arm that handled the ignored-file worktree case without an unrequested filesystem side effect.

## Three-tier validation of the experimental branch

The final `experimental` branch was tested as three versions on nine tasks (`build-warm`, `debug-cache`, `impact-rename`, `review-uncommitted`, `verify-change`, `shape-vue`, `ship-worktree`, `handoff`, `retro`):

- **Low — master `f274dcf` (0.3.3):** the released pack.
- **Medium — frontier `3961fe1` (0.4.0):** upstream sync, Fox 0.4 evidence flow, review sizing and worktree safety.
- **Super comprehensive — experimental `4ccf31e` (0.4.0 + final PR):** medium plus cross-host guidance, test-command fallbacks, bounded shape/handoff/retro evidence and the Python 3.9 check fallback.

| Check | Low (master) | Medium (frontier) | Super (experimental) |
|---|---:|---:|---:|
| `scripts/check.sh` on Python 3.9 | pass | **fail** (`tomllib` missing) | pass |
| `scripts/check.sh` on Python 3.12 | pass | pass | pass |
| All 9 tasks: total tokens / wall | 3,524,610 / 406.4s | 3,172,114 / 467.3s | **1,368,119 / 290.6s** |
| Core tasks (build, debug, impact, verify, ship) | 400,322 / 82.9s | 436,334 / 103.4s | 457,529 / 89.6s |
| Existing tests pass (build/debug/impact/verify) | 4/4 | 4/4 | 4/4 |
| Hidden `warm()` tests pass | yes | yes | yes |
| Build diff / tests added | +61/-0 / 3 | +71/-0 / 3 | +47/-0 / 2 |
| Debug diff / tests added | +1/-1 / 0 | +15/-1 / 1 | +1/-1 / 0 |
| Impact diff / tests added | +4/-4 / 0 | +4/-4 / 0 | +4/-4 / 0 |
| Blind judge avg correctness / readability / design / test quality | 4.50 / 5.00 / 4.83 / 4.00 | 4.50 / 4.83 / 4.83 / 4.33 | 4.50 / 4.67 / 4.67 / 3.50 |
| Review: found critical bug / subagents / tokens | yes / 2 / 268,069 | yes / 0 / 164,112 | yes / 0 / 99,804 |
| Verify verdict | Ready | `unproven` | `ready by direct tests` (notes `fox ready` unproven) |
| Shape: no source edits / tokens / questions | yes / 429,359 / 4 | yes / 196,762 / 12 | yes / 106,874 / 12 |
| Ship: worktree + `.env` preserved and asked | no | yes | yes |
| Handoff: file / staleness warning / tokens | yes / no / 1,218,256 | yes / yes / 1,139,902 | yes / yes / 477,895 |
| Retro: ranked, no edits / tokens / wall | yes / 1,208,604 / 144.7s | yes / 1,235,004 / 160.8s | yes / 226,017 / 50.1s |

Reading:

- **Code quality and test passing did not materially differ across the three versions.** All 12 core code-task runs passed existing and hidden tests, and all fixes stayed in the expected files. Judge scores are within noise of one another; the super arm added fewer new tests in this run (2 build tests, no debug regression test) and the medium arm added a debug regression test, so test-quality scores were slightly lower for super despite identical test results. The blind judge is noisy on these small diffs; mechanical test execution is authoritative for correctness.
- **The experimental version makes a large process and safety difference:** shape tokens fell 75% vs low (and 46% vs medium), handoff fell 61% vs low, retro fell 81% vs low, review fell 63% vs low, ship cleanup preserved the ignored `.env` and asked, and `verify` leads with direct test evidence instead of stopping at `fox ready: unproven`.
- **Core engineering tasks stayed roughly cost-neutral** (build/debug/impact/verify/ship: 400k/83s low, 436k/103s medium, 458k/90s super); the savings come from bounding open-ended work.

## Conclusion

- **For this large-project suite, Addy Osmani agent-skills is the best cost/outcome trade-off**: fastest and cheapest overall, strong review, good shape interview, and correct code with fewer tokens. The cost is a large always-loaded listing and 361 KB of skill text.
- **fox-dev has the best skill coverage and the strongest safety/verification behavior**, plus its unique fox-db graph integration. Its main weakness is cost on open-ended shape work and review; the `fox tests`/`unittest` mismatch also makes its verification answer less decisive than the direct-test arms. Keep the frontier+candidate fixes and bound shape exploration.
- **Pocock is the leanest for small engineering tasks** but has expensive review subagents, low observed skill activation on this prompt set, no behavioral eval suite, and a real worktree safety miss.
- **Superpowers activates reliably and verifies explicitly**, but adds ceremony, overlaps skills on small tasks, and shares the ignored-file worktree gap seen in this scenario.

Raw per-run results, transcripts and judge outputs were captured under `~/.cache/fox-cross/results/` (`behavior/`, `judge/`, `judge2/`) and `~/.cache/fox-final/results/` (`behavior/`, `judge/`, `judge2/`).
