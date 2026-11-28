# Remember: agent instructions

## Start of every session
Read [docs/architecture.md](docs/architecture.md) unless it's already in your context. It's the system overview: components, diagram and decisions.

## Binding docs
Requirements, decisions and `design.md` files are binding. If one seems wrong, or blocks the work, NEVER work around it silently. Stop, flag it, and ask the user for approval before deviating. Give a detailed, concrete justification: what you tried, what fails (with evidence: errors, measurements, file:line), why the doc must change, and the exact change you propose.

## Commands
- `scripts/trace check`: traceability check. Errors fail; warnings don't. The agent hooks and the git pre-commit hook run it too.
- `scripts/trace diagrams`: render D2 diagrams under `docs/` to SVG. Needs D2 with the TALA layout.
- `python3 scripts/trace_test.py`: tests for the trace script.
- Once per clone: `git config core.hooksPath .githooks`. Codex users also trust the repo hooks once via `/hooks`.
- Build and test commands are in each component's `AGENTS.md`.

## Doc map
- [docs/requirements.md](docs/requirements.md): system requirements and usage assumptions.
- [docs/decisions/](docs/decisions/): one file per decision.
- [docs/roadmap.md](docs/roadmap.md): committed milestones, as lists of features.
- [docs/features/](docs/features/): per feature, `requirements.md`, plus `design.md` when it crosses components.
- [docs/plans/](docs/plans/): one plan per milestone: feature order, constraints, risks. No step lists.
- Components: [core/](core/) and [android/](android/). Before working in one, read its `AGENTS.md` and `design.md`.
- Skills: `.agents/skills/` (`.claude/skills` links there). Refer to skills by name.
- Not part of the flow: [docs/ideas.md](docs/ideas.md) and every `README.md`. Don't read them unless asked.

## Rules
- Docs change in the same PR as the code. Git history is the change record.
- Give an ID only to something concrete enough to fail a test: a number or an observable behaviour. Reasons go in decisions; details go in feature specs and design docs.
- IDs: `SYS-NN` system requirement, `DEC-NNN` decision, `<FEAT>-NN` feature criterion. Edit in place and keep the ID. Delete freely, but never reuse an ID: the next one is the highest ever used, including in git history. Whether a requirement is functional or non-functional is shown by its heading, never by its ID.
- Requirements use EARS: "The system shall …", "When …, the system shall …", "While …, the system shall …", "If …, then the system shall …", "Where …, the system shall …". Anything that applies only with devices starts with "Where physical buttons are in use". Feature criteria may name the responsible part ("the hub shall …").
- System requirements never mention hardware or design choices; details such as which settings an action has go in design docs. An open choice goes in `docs/ideas.md`; a choice that's made becomes a decision.
- A decision is a choice that constrains more than one component or is expensive to reverse. Otherwise it goes in the component's `design.md`.
- Decision file format: `# DEC-NNN: title`, then `- **Status:**` and `- **Driven by:**` labels, then `## Decision`. Add `## Why` and `## Consequences` too: they're optional, but aim to include them.
- Refined decision: edit it in place. Reversed decision: write a new one, set the old one's status to `superseded by [DEC-nnn](…)`, and keep its file. A decision may have no SYS parent; project reasons go in the prose.
- Links point upward only, to the level directly above: component docs → features (and their criteria) → SYS requirements and decisions. Component docs never cite SYS or DEC. Decisions can be cited from feature, system-level and plan docs. Never keep "used by" lists.
- Every reference to a requirement, decision or doc is a markdown link, with the ID as the link text: `[SYS-03](../requirements.md)`. A decision link may add the decision's title, copied exactly from its heading: `[DEC-002: Rust core with native UIs](decisions/002-rust-core-native-uis.md)`. Only decisions have titles. `scripts/trace check` rejects bare IDs in prose and titles that don't match the heading.
- Features are things a user can do, never technical layers, and are named so they'd survive a hardware change. The roadmap lists only features.
- Adding a feature to the roadmap creates `docs/features/<name>/requirements.md` as a stub: a title and a `Constraints:` list. Its first bullet links the requirements the feature relies on, and each decision it relies on gets its own bullet, with its title. Its full spec (a criteria table with a Why column, plus `design.md` if it crosses components) is written when its work starts. Criteria that depend on a design choice cite that decision.
- No interface docs and no task files. Before hardware ships, each protocol is described in exactly one place.
- Tests carry `// verifies <ID>`.
- Diagrams are Mermaid by default, inline in the doc. Use D2 only when the user chooses it for a diagram:
  - `docs/diagrams/<name>.d2` holds structure only and starts with `...@styles`.
  - `docs/diagrams/styles.d2` holds the visual classes.
  - `scripts/trace diagrams` renders the SVG, which the doc embeds next to a link to the `.d2`.
  - Read and edit the `.d2`, never the `.svg` or `styles.d2`.
- Update `docs/architecture.md` in the same PR as any decision that changes how the parts relate.
- Ideas from `docs/ideas.md` join the work only when the user promotes them explicitly.
- `CLAUDE.md` only imports this file and the architecture doc. Put every new rule or note here, never in `CLAUDE.md` (including Claude Code's "remember this" or `/memory` additions), so every agent sees it.
- Never create `CLAUDE.local.md`. Don't `@`-import files in `AGENTS.md`; link them instead.

## Workflow
- Milestone: in the planning step, read the roadmap, requirements and architecture, and write `docs/plans/<milestone>.md`. Scope changes edit the roadmap and the plan together. Mark finished milestones done.
- Feature: in the planning step, expand the stub into the full spec and plan the implementation. Implement in a fresh session, with `verifies` tags. `scripts/trace check` must pass. Run the `trace-review` skill (once added) in a fresh context. Docs and code merge together.
- Change: edit in place, find the dependents (`trace impact` once added; grep until then), update them, and flag anything that needs the user's decision.
- Replacing a decision: write the new one (driven by the same SYS requirements if they still hold), mark the old one superseded, and update or delete everything that cites the old one. Then confirm every SYS requirement is still addressed. If hardware shipped under the old decision, the new one's consequences say what happens to existing owners.
