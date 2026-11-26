---
name: shape
description: Turns an idea or change request into an agreed spec. Use BEFORE exploring code or writing any code when asked to add, build or change a feature or behaviour (e.g. "add a rate limiter to this API"), or on "grill me", "interview me", "spec this", even when it looks quick to do directly.
---

# Shape

Reach a shared understanding with the user, then write a one-page spec. `plan` slices it and `review` checks the diff against it.

## 0. Anything to shape?

- **The request says everything that matters** (one-line fix, obvious test): skip this skill, work through `fox-dev:build`, and state any choice you made in one line.
- **Still a vague idea** (no clear user, problem or direction): offer 3 to 5 different directions, each with what it bets on, recommend one, and grill on the one the user picks.
- Otherwise continue. On "skip questions", list your significant assumptions and proceed.

## 1. Look facts up yourself

Facts are your job; decisions are the user's. Read the code, docs, ADRs, git history and prior specs before asking anything.

## 2. Grill in rounds

Ask every decision whose prerequisites are settled in one numbered round, each with a recommended answer worded so "yes" accepts it:

```
**Q1 - <title>**: <question>
-> Recommended: <answer and one-line reason>
```

Recompute after each round. Done when no decision is open and the user confirms your restatement. A decision only someone else can answer goes under Open questions.

Keep a numbered **assumptions list** the user can strike through: platform, data shape, error behaviour, scale, callers.

## 3. Write the spec

Save where the repo keeps docs, else `docs/specs/YYYY-MM-DD-<slug>.md`:

```markdown
# <Feature>
**Objective:** what changes for whom, and why.
**Non-goals:**
**Acceptance criteria:** numbered, observable, testable.
**Test seams:** the public interfaces the tests will drive (prefer existing ones).
**Commands:** build, test, lint, run, copied from the repo.
**Global constraints:** version floors, naming, compatibility, project rules.
**Decisions / Open questions / Assumptions:**
```

For a change to something already specced, write a delta spec beside the original. If a question is about feel (a state model, a layout), build a throwaway prototype ([LOGIC.md](LOGIC.md), [UI.md](UI.md)) and fold the verdict back in.

Done when the user approves the written spec. Then call the Skill tool with `fox-dev:plan` (multi-step work) or `fox-dev:build` (one slice).

## With fox-db (when the `fox_*` tools are listed)

- `fox_memory op=recall q=<topic>` for past decisions and failed approaches before the first round.
- `fox_find q=<topic> kind=doc` for existing specs and ADRs.

Derived from: mattpocock-skills grilling, to-spec, prototype, to-questionnaire; superpowers brainstorming; agent-skills interview-me, idea-refine, spec-driven-development (MIT, see NOTICE.md).
