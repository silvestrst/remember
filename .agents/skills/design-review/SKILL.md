---
name: design-review
description: Check feature specs, feature or component design.md files and milestone plans against the system requirements, accepted decisions and architecture doc. Run it at the end of every design session, in a fresh subagent that hasn't seen the design conversation, before the docs merge. Also run it after a system requirement, decision or the architecture changes. It reports findings and edits nothing.
---

# Design review

A design session writes feature specs and design docs with the system docs in view. This review checks the result independently: it reads only what's written, not what the designer meant.

## Run it in a fresh context
If this session wrote or discussed the docs under review, don't review them here. Spawn a fresh subagent at medium reasoning effort, to keep the review quick and cheap:
- In Claude Code, use the `design-reviewer` agent type (`subagent_type: "design-reviewer"`). It's set to medium effort.
- Elsewhere, spawn a fresh general-purpose subagent (not a fork) at medium effort.

Give it:
- the path of this file, with the instruction to follow it, and
- the paths to review.

Give it nothing else: no summary of the design, no reasons and no intent. The review must not rely on anything the caller has already read.

## Inputs
The paths to review. If none are given, use the feature specs, `design.md` files and milestone plans changed on this branch or in the working tree:
- `git diff --name-only main...`
- `git status --porcelain`

## Read, in this order
1. `docs/requirements.md`: system requirements and usage assumptions.
2. Every file in `docs/decisions/` whose status is `accepted`.
3. `docs/architecture.md`.
4. Each doc under review. For a component `design.md`, also read the feature `requirements.md` files listed under its `## Features`. Read only the requirements it references there (`ALL`, `1, 3`, `ALL EXCEPT 2`).

Don't read `docs/ideas.md` or any `README.md`.

## Check
1. **Conflicts:** anything that contradicts a system requirement, an accepted decision or the architecture. Examples: data leaving the phone, a component taking on another's job, a data flow the architecture doesn't show, behaviour that breaks a number in a requirement.
2. **Gaps:**
   - Feature spec: system requirements that this feature is clearly responsible for, going by its introduction and the roadmap, which no criterion covers. Also usage assumptions it ignores.
   - Milestone plan: system requirements in the milestone's scope that none of its features cover, and features ordered before the foundations they build on.
   - Component design: a decision's consequence that applies to this component but isn't handled.
3. **Feature spec format:**
   - Kiro layout: `## Introduction`, `## Requirements`, `### Requirement N: title`, a `**User Story:**` line, and `#### Acceptance Criteria` as numbered `N. <FEATURE>-NN: …` items.
   - EARS with capitalised keywords (WHEN, WHILE, IF … THEN, WHERE, THE … SHALL).
   - Each criterion concrete enough to fail a test: a number or an observable behaviour, not "obvious", "fast" or "easy".
   - No citations of system requirements or decisions.
4. **Component design:**
   - Its `## Features` list references every requirement the design implements, and nothing it doesn't.
   - A `## Foundation` section relies only on the system docs, and says what's built, what's stubbed and what the tests show, concretely enough to implement and test from alone.
   - It's detailed enough to implement from the design and those requirements alone, without the system docs. Anything an implementer would need to look up in a system doc is a gap: name it.

## Report
List findings, most severe first: conflicts, then gaps, then format. For each, give:
- the doc and line (`docs/features/log-action/requirements.md:12`),
- the system requirement or decision it concerns, by ID, if any,
- what's wrong, in one or two sentences, and
- a proposed fix.

If a system doc itself looks wrong, say so as its own finding. Don't propose working around it. If there are no findings, say so plainly. Don't edit any file.
