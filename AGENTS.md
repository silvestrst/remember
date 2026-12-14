# Remember: agent instructions

Remember is a one-tap action logger for people with memory difficulties: they log actions, such as taking medication, and see them on a calendar.

## Stages
Work is in one of two stages, and each has a skill. Load the stage's skill before reading further docs or changing anything:
- `design`: milestone plans, the roadmap, feature requirements, feature or component `design.md` files, decisions, system requirements, architecture.
- `implement`: code and tests in a component.

Pick the stage from the request. If the request doesn't make it clear, or needs both stages, ask the user, then load the skill for the stage that comes first. Never design and implement in the same session. Questions, and changes to tooling (scripts, hooks, CI, these instructions and skills), need neither stage.

## Binding docs
Requirements, decisions and `design.md` files are binding. If one seems wrong, or blocks the work, NEVER work around it silently. Stop, flag it, and ask the user for approval before deviating. Give a detailed, concrete justification: what you tried, what fails (with evidence: errors, measurements, file:line), why the doc must change, and the exact change you propose.

## Commands
- `scripts/trace check`: checks that each component `design.md` lists existing feature requirements, and that every `verifies` tag names an existing criterion. Errors fail. Warnings (criteria with no test) don't. The agent hooks and the git pre-commit hook run it too.
- `python3 scripts/trace_test.py`: tests for the trace script.
- Once per clone: `git config core.hooksPath .githooks`. Codex users also trust the repo hooks once via `/hooks`.
- Build and test commands are in each component's `AGENTS.md`.

## Doc map
- [docs/requirements.md](docs/requirements.md): system requirements and usage assumptions.
- [docs/decisions/](docs/decisions/): one file per decision.
- [docs/architecture.md](docs/architecture.md): system overview: components, diagram and decisions.
- [docs/roadmap.md](docs/roadmap.md): committed milestones, each with its foundations and features.
- [docs/features/](docs/features/): per feature, `requirements.md` in Kiro's format, plus `design.md` when it crosses components.
- [docs/plans/](docs/plans/): one plan per milestone: the order of its foundations and features, constraints, risks. No step lists.
- Components: [core/](core/) and [android/](android/), each with an `AGENTS.md` (how to work in it) and a `design.md` (what it does).
- Skills: `.agents/skills/` (`.claude/skills` links there). Refer to skills by name. `design` and `implement` are the stages. `design-review` checks design docs against the system docs.
- Not part of the flow: [docs/ideas.md](docs/ideas.md) and every `README.md`. Don't read them unless asked.

## Rules
- Docs change in the same PR as the code. Git history is the change record.
- IDs: `SYS-NN` system requirement, `DEC-NNN` decision, `<FEATURE>-NN` feature criterion, where `<FEATURE>` is the feature's folder name in capitals (`LOG-ACTION-01`).
- One direct trace only: each component `design.md` lists the feature requirements it implements, and tests carry `// verifies <FEATURE>-NN`. Everything else complies with the system docs without linking to them.
- `CLAUDE.md` only imports this file. Put every new rule or note here, or in the skill for its stage, never in `CLAUDE.md` (including Claude Code's "remember this" or `/memory` additions), so every agent sees it.
- Never create `CLAUDE.local.md`. Don't `@`-import files in `AGENTS.md`; link them instead.
