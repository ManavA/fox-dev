# Fox for agent development

Fox pairs **fox-dev**, a workflow plugin for Claude Code and Codex, with **fox-db**, a local code index and shared memory. Use one workflow from spec to PR, with repository context at the steps where it matters.

- Shape and plan with previous decisions, ADRs and failed approaches in view.
- Find the code to change and trace its callers before implementing a fix or reviewing a diff.
- Run only the tests that reach a change, once for each state of the code, and let every later step read that result.
- Get one verdict before you ship: `fox ready` joins test evidence, untouched callers and conflicts with other checkouts.
- Carry the goal, decisions and next steps into a fresh session with a handoff packet.

fox-dev also works on its own. Its workflows use repository search, Git and project docs when fox-db is unavailable or the index has gaps.

## The fox package

| Part | What it does |
| --- | --- |
| [fox-db](https://github.com/ManavA/fox-db) | Local code graph, index and shared memory behind the `fox_*` MCP tools and the `fox` CLI. |
| [fox-dev](https://github.com/ManavA/fox-dev) | This plugin: one workflow from spec to PR for Claude Code and Codex. |
| [Fox app](https://github.com/ManavA/fox-app) | A Mac app that runs Claude Code, Codex, DeepSeek, Grok Build, Muse Code, Gemini, Copilot, OpenCode and more side by side, with fox-db and fox-dev built in. Derived from T3 Code. |

## Install both

Run the installer from fox-db to put `fox` and `foxd` in `~/.foxdb/bin`. Then install both plugins for your host. See the [fox-db setup guide](https://github.com/ManavA/fox-db/blob/main/AGENTS-SETUP.md) for prerequisites and manual setup.

```sh
curl -fsSL https://raw.githubusercontent.com/ManavA/fox-db/main/scripts/install.sh | sh
```

### Claude Code

```sh
claude plugin marketplace add ManavA/fox-db
claude plugin install foxdb@foxdb
claude plugin marketplace add ManavA/fox-dev
claude plugin install fox-dev@fox-dev
```

### Codex

```sh
codex plugin marketplace add ManavA/fox-db
codex plugin add foxdb@foxdb
codex plugin marketplace add ManavA/fox-dev
codex plugin add fox-dev@fox-dev
```

Codex asks you to review fox-db's hooks with `/hooks` before they run.

Since version 0.176.0, Codex CLI [shows the model only the names of skills](https://developers.openai.com/codex/skills), so it rarely picks one from a plain request. Either name the skill, for example `$build fix the off-by-one in paginate`, or show the descriptions again in `~/.codex/config.toml`:

```toml
[features]
omit_skill_descriptions = false
```

Then restart Codex. If it still answers directly, add a line to your `AGENTS.md` that tells it to open the skill whose description matches before it starts.

### Start in a project

From the project root, put `fox` on the shell's PATH and index the project before starting a fresh session:

```sh
export PATH="$HOME/.foxdb/bin:$PATH"
fox index .
```

`fox check` needs fox-db 0.3.0. `fox ready`, `fox tests`, `fox radar`, `fox why` and `fox map` need fox-db 0.4.0. On older releases, or without fox-db, the skills use Git, repository search and the project's own test commands.

Ask the agent to use `fox_find` to locate a function you know, then try `/fox-dev:shape` in Claude Code or ask Codex to use the shape skill. Keep the PATH addition in your shell configuration if you want it in future sessions. If you already configured fox-db manually for this host, keep that setup or switch to the plugin so the tools and hooks run once.

Both hosts get fourteen core skills. The two bundled agents install with the plugin in Claude Code only. For frontend and writing skills, install `fox-dev-extras@fox-dev` from the same marketplace using your host's plugin install command. For a standalone fox-dev install, run just the two fox-dev commands for your host. From a local clone, pass its path to `marketplace add`. After updating the clone, run `claude plugin marketplace update fox-dev` followed by `claude plugin update fox-dev@fox-dev`, or rerun `codex plugin add fox-dev@fox-dev`.

Use fox-dev to run the workflow and call Matt Pocock's skills by name for techniques like TDD.

### Agents in Codex (optional)

A Codex plugin cannot carry agents. To add them, copy the two TOML files from a clone of this repository:

```sh
mkdir -p ~/.codex/agents && cp plugin/codex-agents/*.toml ~/.codex/agents/
cp plugin/NOTICE.md ~/.codex/fox-dev-NOTICE.md
```

They are named `fox_dev_implementer` and `fox_dev_reviewer`. They take their permissions from the session, so the reviewer is read-only by instruction, not by sandbox.

### dsh

dsh reads skills from `~/.dsh/skills/`. From a clone of this repository:

```sh
mkdir -p ~/.dsh/skills
for s in plugin/skills/*/; do
  n=$(basename "$s")
  if [ -e ~/.dsh/skills/"$n" ] || [ -L ~/.dsh/skills/"$n" ]; then echo "kept your $n"; else cp -R "plugin/skills/$n" ~/.dsh/skills/; fi
done
cp plugin/NOTICE.md ~/.dsh/fox-dev-NOTICE.md
```

It never overwrites a skill you already have. A line `kept your build` means that name was taken and the fox-dev one was not installed. To update, move the old fox-dev skill directories aside and repeat the copy.

Skill names lose the `fox-dev:` prefix there: `fox-dev:build` becomes `build`. The two agents have no equivalent in dsh, so reviews and tasks run in the main session.

## What we measured

For 0.4.0 we checked the cases its new descriptions put at risk (Claude Code 2.1.358, Sonnet 5.5, 60 short runs). `build` now loads for small fixes and wrote a failing test first in all 11 runs where it loaded; with the earlier wording it loaded in none of 8, and none wrote a test. `shape` loaded in all 5 runs of two open feature requests and asked before building. The samples are small. See [the results](evals/RESULTS.md#040-descriptions-2026-12-26).

The runs below predate 0.4.0 and have not been repeated.

In the historical Claude Code firing eval, fox-dev picked the expected skill on 36 to 40 of 48 runs across three runs of the suite, compared with 31 of 48 for superpowers plus mattpocock-skills. A later 0.1.1 run and targeted rerun scored 64 of 72 with zero false fires across 16 control runs. The first request was about 9,050 tokens in the fourteen-skill run and about 10,930 for the comparison stack in the original run, using slightly different fixtures. See [firing eval results](evals/RESULTS.md).

The historical outcome evals found similar code quality across fox-dev, the comparison stack and no skills. Skills rarely fired during autonomous runs, and loading plugins added roughly 8 to 15 percent to run cost in that setup. Those experiments measured the skill pack. The combined fox-db workflow has yet to be benchmarked there. See [outcome evals](evals/outcome/).

The [offline impact-first eval](evals/impact-first/) grades caller coverage and the order of edits and checks from scripted traces.

## Skills

Core skills can load when a request matches their description. Handoff and retro are invoked explicitly. Swarm runs from a plan or by explicit invocation.

| Command | Use it for |
|---|---|
| `/fox-dev:shape` | Turning an idea or change request into an agreed one-page spec: questions, assumptions, optional prototype. |
| `/fox-dev:design` | Interface and seam decisions, deep modules, ADRs and glossary terms. |
| `/fox-dev:plan` | Breaking a spec into vertical, test-first tasks with dependencies. |
| `/fox-dev:build` | Test-first implementation: failing test, watch it fail, minimal code, commit per slice. |
| `/fox-dev:impact-first-refactor` | Listing every call site before changing a signature, then checking the pending diff with `fox check`. |
| `/fox-dev:swarm` | Running two or more independent tasks in parallel, one writer per worktree, with fresh reviewers. |
| `/fox-dev:debug` | Root-cause debugging: reproduce, minimise, test the leading hypothesis, fix with a regression test. |
| `/fox-dev:review` | Reviewing a diff, uncommitted work included, against its spec and the repo's standards, and handling feedback. Large diffs get fresh-context reviewers. Bug hunting is left to the built-in `/code-review` and `/security-review`. |
| `/fox-dev:verify` | Reporting whether a change is ready, blocked or unproven, from evidence that already exists. |
| `/fox-dev:ship` | Finishing a branch: evidence gate, clean commits, merge or PR, PR description. The built-in `/ship` commits everything and pushes without this gate. |
| `/fox-dev:handoff` | Only when you call it: a handoff document for the next session. |
| `/fox-dev:retro` | Only when you call it: a retrospective on a session, proposing changes to checks, standards, CLAUDE.md and tooling. |
| `/fox-dev:research` | Answering library and API questions from primary sources, with cited notes. |
| `/fox-dev:write-for-agents` | Writing skills, CLAUDE.md or AGENTS.md files and subagent briefs. |
| `/fox-dev-extras:ui` | Frontend design: visual direction, layout, accessibility, and checking the result in a browser. Loads only for UI work. |
| `/fox-dev-extras:prose` | Plain, concise docs, READMEs, changelogs, commit and PR wording, and reports. Loads only for writing tasks. |

Agents (Claude Code): `fox-dev:reviewer`, a zero-context reviewer that returns `path:line` findings, and `fox-dev:implementer`, which takes one task test-first in its own worktree.

fox-dev loads skill bodies on demand. The fox-db plugin supplies the index tools and its own hooks.

## Acknowledgements

fox-dev merges and condenses three MIT-licensed skill packs; [NOTICE.md](NOTICE.md) maps each
fox-dev skill to its sources and carries their license notices.

1. superpowers, by Jesse Vincent. https://github.com/obra/superpowers
2. mattpocock-skills, by Matt Pocock. https://github.com/mattpocock/skills
3. agent-skills, by Addy Osmani. https://github.com/addyosmani/agent-skills
4. humanlayer/skills, `show-me` (the PR summary menu in `ship`, through mattpocock-skills' `pr`). https://github.com/humanlayer/skills

The outcome evals follow Stanford CS329Z, Engineering AI Agents (Fall 2026,
https://cs329z.stanford.edu/): Lecture 12, Data Selection & Quality; Lecture 13, Evaluation
Fundamentals & Benchmark Design; Lecture 15, LLM-as-Judge & Evaluation Infrastructure; and
Lecture 16, the SWE-bench guest lecture. Their method references are in
[evals/outcome/README.md](evals/outcome/README.md#references), among them:

5. Jimenez, C. E., et al. (2023). SWE-bench: Can Language Models Resolve Real-World GitHub Issues? https://arxiv.org/abs/2310.06770
6. Zheng, L., et al. (2023). Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena. https://arxiv.org/abs/2306.05685
7. Zhu, Y., et al. (2025). Establishing Best Practices for Building Rigorous Agentic Benchmarks. https://arxiv.org/abs/2507.02825
8. Kapoor, S., et al. (2024). AI Agents That Matter. https://arxiv.org/abs/2407.01502

## License

fox-db is a separate project licensed under AGPL-3.0-or-later. fox-dev is MIT. See [LICENSE](LICENSE). fox-dev is derived in part from MIT-licensed work by Matt Pocock, Jesse Vincent and Addy Osmani; their notices are in [NOTICE.md](NOTICE.md), which also ships inside the plugin.

Changes are listed in [CHANGELOG.md](CHANGELOG.md).

## Contributing

fox-dev is free and open source (MIT). See [CONTRIBUTING.md](CONTRIBUTING.md).
