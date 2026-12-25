---
name: ship
description: Finishes a branch or release. Use for commits, PRs, merges and release cuts.
---

# Ship

Take a finished branch to merged, PR'd or parked, with nothing broken on the way. The built-in `/ship` is a different command: it commits everything and pushes without this gate.

## 1. Evidence gate

1. **Get the verdict** from [verify](../verify/SKILL.md): `fox ready`, or its steps without fox-db 0.4.0. Do not repeat a passing run on an unchanged tree; a commit does not change the tree. `blocked` stops shipping. For `unproven`, name what is missing and let the user decide.
2. **Check the project's gates** from CLAUDE.md, AGENTS.md, CONTRIBUTING or CI config, and the commands the acceptance criteria name. Leave to CI what CI runs. Run the rest once, one heavy command at a time, in the background if slow.
3. **Check committed callers.** For a signature change, rename or removal already committed on the branch, find it in `git diff <base>...HEAD` and trace its callers with `fox_graph target=<symbol> rel=impact` or repository search.
4. **Scan the diff** (`git diff <base>...HEAD` plus pending changes) for deleted or skipped tests, loosened assertions, new lint or type suppressions, stubs standing in for behaviour, and swallowed errors. Justify each or remove it. Report each by `path:line`, not by quoting the line; for a removed line, give the base path and line, marked `(removed)`: a suppressed or TODO line often holds a secret-like value, and the report lands in logs and PR bodies.

If a gate fails, report it and stop before committing or shipping. Judge a subagent's "tests pass" by its diff and the output it quotes; run its command only when the output is missing or the diff changed after it.

## 2. Commits

- Check the branch, the base (ask if unclear) and whether you are in a linked worktree; `git status` shows only the intended change.
- Commit by path (`git add -- <paths>`, then `git commit -m <message> -- <paths>`), so nothing else already staged goes in.
- Each commit is one logical change that builds on its own; messages say why. Project commit rules (no attribution lines, sign-off, formats) override defaults.

## 3. Offer the choice

1. **Merge locally** into the base. If the base had moved, run `fox tests diff --run` (or the affected tests) once on the merged result. Then remove worktrees you created, by the rule below.
2. **Push and open a PR**: `git fetch` first and check again only if the base moved. Run `fox radar` before opening it, to find parallel work that Git merges cleanly but that breaks the code; without it, compare changed files with the other open branches. Never force-push a shared branch without permission. Confirm pushes unless the user asked.
3. **Keep the branch** and report its name and worktree path.

Discarding work needs the user to confirm by name.

### Remove a worktree

`git worktree remove` deletes ignored files such as `.env` without a warning. List everything that was never committed first: `git status --porcelain -uall --ignored`. Build output and installed dependencies can go. For anything else, leave the worktree in place, show the list and ask: commit, move, delete or keep. No answer means keep. Do not clear the list yourself with `rm`, `git clean`, `git stash`, `git restore` or `--force`.

## 4. PR body

```markdown
## Summary
<the smallest visual that makes the point: pseudocode, call tree, file tree or diff sketch>

## Evidence
**Before:** <failing run or screenshot>  **After:** <passing run or screenshot>

## Merge danger
**Door:** one-way | two-way. **Blast radius:** <who or what could break>

## Deferred
<findings left open, suites left to CI, and each `Ruling:` from the ledger; omit if none>
```

A one-way door (data migration, deleted API, published format) states its rollback plan. A down migration restores the shape, not the data: back up what the change drops and test restoring it.

Run `fox drift` only when the PR touches cited docs or the symbols they describe.

## 5. Releases

Follow the repo's release recipe. Otherwise use semver, write the changelog entry in the same change, and tag (`git tag -a vX.Y.Z`). Publishing and pushing tags need confirmation. Production launches go behind a flag or in stages with named rollback signals.

Done when the chosen option is complete and you have reported the branch, commit range and PR link.

Derived from: superpowers finishing-a-development-branch, verification-before-completion; mattpocock-skills pr (Summary menu from Dex Horthy's show-me, humanlayer/skills); agent-skills git-workflow-and-versioning, shipping-and-launch (MIT, see NOTICE.md).
