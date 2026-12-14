---
name: design
description: Design stage. Use before writing or changing a milestone plan, the roadmap, a feature's requirements, a component's foundation, a feature or component design.md, a decision, the system requirements or the architecture doc. Loads the system docs, the rules for each kind of design doc, and the review that ends every design session.
---

# Design

## First, read the system docs
1. `docs/requirements.md`: system requirements and usage assumptions.
2. Every decision in `docs/decisions/` whose status is `accepted`.
3. `docs/architecture.md`.

Feature requirements must comply with them, and so must every design doc and plan. If one of them seems wrong, or blocks the design, follow Binding docs in `AGENTS.md`.

## System requirements
- They use EARS in sentence case: "The system shall …", "When …, the system shall …", "While …, the system shall …", "If …, then the system shall …", "Where …, the system shall …". Anything that applies only with devices starts with "Where physical buttons are in use".
- They never mention hardware or design choices. Details such as which settings an action has go in design docs. An open choice goes in `docs/ideas.md`; a choice that's made becomes a decision.
- Whether a requirement is functional or non-functional is shown by its heading, never by its ID.

## IDs
- Give an ID only to something concrete enough to fail a test: a number or an observable behaviour. Reasons go in decisions; details go in feature requirements and design docs.
- Edit in place and keep the ID. Delete freely, but never reuse an ID: the next one is the highest ever used, including in git history.

## Decisions
- A decision is a choice that constrains more than one component or is expensive to reverse. Otherwise it goes in the component's `design.md`.
- File format: `# DEC-NNN: title`, then `- **Status:**` and `- **Driven by:**` labels, then `## Decision`. Add `## Why` and `## Consequences` too: they're optional, but aim to include them.
- Refined decision: edit it in place. Reversed decision: write a new one, set the old one's status to `superseded by [DEC-nnn](…)`, and keep its file. A decision may have no SYS parent; project reasons go in the prose.
- Update `docs/architecture.md` in the same PR as any decision that changes how the parts relate.

## Citing system docs
- SYS and DEC are cited only in system-level docs: requirements, decisions, architecture, roadmap and plans. Feature docs, component docs and code never cite them: they comply with the system docs, and the review checks that. Never keep "used by" lists.
- In system-level docs, every reference to a requirement, decision or doc is a markdown link, with the ID as the link text: `[SYS-03](../requirements.md)`. A decision link may add the decision's title, copied exactly from its heading: `[DEC-002: Rust core with native UIs](decisions/002-rust-core-native-uis.md)`. Only decisions have titles.

## Features
- Features are things a user can do, never technical layers, and are named so they'd survive a hardware change. The roadmap lists features, plus foundations (see Component designs).
- Adding a feature to the roadmap creates `docs/features/<name>/requirements.md` as a stub: `# <name>`, then `## Introduction` with a sentence saying what the user can do.
- The full feature requirements are written when the feature's work starts, in Kiro's format. After the introduction comes `## Requirements`. Each user goal gets a `### Requirement N: <title>` heading, a `**User Story:** As a …, I want …, so that ….` line, and `#### Acceptance Criteria` as a numbered list of `N. <FEATURE>-NN: <EARS criterion>` items.
- Criteria use EARS with Kiro's capitalised keywords: "THE app SHALL …", "WHEN … THE app SHALL …", "WHILE … THE app SHALL …", "IF … THEN THE app SHALL …", "WHERE physical buttons are in use … THE app SHALL …". They may name the responsible part ("THE hub SHALL …").
- Requirement numbers are positions. Add new requirements at the end. When one is removed or reordered, update the component designs that reference the feature in the same PR. Criterion IDs are the stable references.
- Add a feature `design.md` if the feature crosses components.
- No interface docs and no task files. Before hardware ships, each protocol is described in exactly one place.

## Component designs
- A component `design.md` has a `## Features` list, with one item per feature it implements, naming which requirements by number: `- [log-action](../docs/features/log-action/requirements.md): ALL`, `: 1, 3` or `: ALL EXCEPT 2`. A feature is listed only once it's designed for that component.
- A foundation is component groundwork that comes before any feature, such as the core's app skeleton. It relies only on the system docs, and the roadmap lists it on its milestone's `Foundation:` line. It's designed in the component's `design.md` under `## Foundation`: what's built, what's stubbed, and what the tests show, concrete enough to implement and test from alone. A foundation has no IDs and no feature requirements. It's done when the component's build and tests pass.
- Implementation reads only the component's design and the requirements it references, never the system docs. So the design must carry everything an implementer needs from the system docs, said in its own words.
- How to build, test and work in the component goes in its `AGENTS.md`, not in `design.md`.

## Other rules
- Diagrams are Mermaid, inline in the doc.
- Ideas from `docs/ideas.md` join the work only when the user promotes them explicitly.

## Workflow
- Milestone: read the roadmap too, and write `docs/plans/<milestone>.md`, with its foundations before the features that build on them. Scope changes edit the roadmap and the plan together. Mark finished milestones done.
- Foundation: write the component's `## Foundation` section, and add the component to its milestone's `Foundation:` line in the roadmap, then review. Implementation follows in a fresh session, with the `implement` skill.
- Feature: expand the stub into the full requirements, write or update the `design.md` of each component it touches (and the feature's own `design.md` if it crosses components), then review. Implementation follows in a fresh session, with the `implement` skill.
- Change: edit in place, find the dependents, update them, and flag anything that needs the user's decision. For changed feature requirements, grep for the component designs that list the feature. For a changed system requirement, decision or architecture, review the feature requirements and designs it could affect (all of them if unsure).
- Replacing a decision: write the new one (driven by the same SYS requirements if they still hold), mark the old one superseded, and update or delete every system-level doc that cites the old one. Then review the feature requirements and designs, and confirm every SYS requirement is still addressed. If hardware shipped under the old decision, the new one's consequences say what happens to existing owners.

## Finish: review
1. `scripts/trace check` passes.
2. Have a fresh subagent (not a fork) at medium effort run the `design-review` skill on the docs you changed. In Claude Code, that's the `design-reviewer` agent type. It re-reads the system docs without this conversation.
3. Fix its findings, or flag them per Binding docs, and re-run it until it's clean.
