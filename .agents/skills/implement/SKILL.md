---
name: implement
description: Implementation stage. Use before writing or changing code or tests in a component (core/, android/, and later ones). Loads only the component's instructions, its design and the feature requirements it references.
---

# Implement

## Read only these
For each component you're changing:
1. Its `AGENTS.md`: how to build, test and work in it.
2. Its `design.md`.
3. The feature `requirements.md` files listed under its `## Features`, if the work is a feature. In each, read only the requirements it references (`ALL`, `1, 3`, `ALL EXCEPT 2`). If a listed feature has a `design.md`, read that too.

Don't read the system requirements, decisions, architecture doc, roadmap or plans (`docs/requirements.md`, `docs/decisions/`, `docs/architecture.md`, `docs/roadmap.md`, `docs/plans/`). Everything the implementation needs must be in the docs above.

Foundation work implements the design's `## Foundation` section and reads no feature requirements.

## While implementing
- Build what the design and the referenced requirements say, and nothing more.
- Tests of feature criteria carry `// verifies <FEATURE>-NN`, comma-separated for several. Foundation tests carry no tags.
- Keep the component's `AGENTS.md` current (build and test commands, toolchain, conventions), in the same PR as the code.
- Don't change `design.md` or feature requirements here. They're design-stage docs.

## Design gaps
If the design and requirements aren't enough to implement from, or seem wrong, stop. Flag it per Binding docs in `AGENTS.md` and propose the change. The change is made in a design session (the `design` skill), and then implementation resumes.

## Finish
- The component's build and tests pass.
- `scripts/trace check` has no errors. A warning for a criterion you implemented means a missing `verifies` tag.
