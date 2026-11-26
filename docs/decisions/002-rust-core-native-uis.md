# DEC-002: Rust core with native UIs

- **Status:** accepted
- **Driven by:** [SYS-12](../requirements.md), [SYS-13](../requirements.md)

## Decision
The app's logic and storage live in one Rust core, shared by every platform. Each platform gets a native UI that calls the core. Android comes first, iOS later.

## Why
- The logic is written once, so Android and iOS behave the same.
- The author knows Rust well.
- Rust has a rich ecosystem and tooling.
- Rust gives memory safety out of the box.

## Consequences
- Each UI needs an FFI binding to the core.
- Builds cross-compile Rust for each phone target.
- A change in the core affects both apps.
