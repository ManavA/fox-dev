---
name: ship
description: "Finishes a branch or a release: green suite, atomic commits, merge or PR, PR body, version and tag. Use BEFORE exploring code on \"ship\", \"open a PR\", \"write the PR description\", \"commit this\" or \"cut a release\", even when one commit looks enough."
---

# Ship

Take a finished branch to merged, PR'd or parked, with nothing broken on the way.

## 1. Green first

Call the Skill tool with `fox-dev:verify`. If any gate fails, report it and stop.

## 2. Commits

- Check the branch, the base (ask if unclear) and whether you are in a linked worktree; `git status` shows only the intended change.
- Each commit is one logical change that builds on its own; messages say why. Project commit rules (no attribution lines, sign-off, formats) override defaults.

## 3. Offer the choice

1. **Merge locally** into the base, re-run the suite, remove any worktree you created.
2. **Push and open a PR**: `git fetch` first and re-verify if the base moved. Never force-push a shared branch without permission. Confirm pushes unless the user asked.
3. **Keep the branch** and report its name and worktree path.

Discarding work needs the user to confirm by name.

## 4. PR body

```markdown
## Summary
<the smallest visual that makes the point: pseudocode, call tree, file tree or diff sketch>

## Evidence
**Before:** <failing run or screenshot>  **After:** <passing run or screenshot>

## Merge danger
**Door:** one-way | two-way. **Blast radius:** <who or what could break>
```

A one-way door (data migration, deleted API, published format) states its rollback plan.

## 5. Releases

Follow the repo's release recipe. Otherwise use semver, write the changelog entry in the same change, and tag (`git tag -a vX.Y.Z`). Publishing and pushing tags need confirmation. Production launches go behind a flag or in stages with named rollback signals.

Done when the chosen option is complete and you have reported the branch, commit range and PR link.

## With fox-db (when the `fox_*` tools are listed)

- `fox_graph rel=impact` with no target gives the blast radius line; `fox drift` lists docs the branch made stale.

Derived from: superpowers finishing-a-development-branch; mattpocock-skills pr (Summary menu from Dex Horthy's show-me, humanlayer/skills); agent-skills git-workflow-and-versioning, shipping-and-launch (MIT, see NOTICE.md).
