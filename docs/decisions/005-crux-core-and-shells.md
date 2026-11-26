# DEC-005: Use Crux for the core and UI shells

- **Status:** accepted
- **Driven by:** [DEC-002](002-rust-core-native-uis.md)

## Decision
The core is built with Crux, a framework that splits an app's core logic from its UI. The core's logic is a Crux app (events, model, view model) with no I/O of its own: it requests effects, and other code carries them out. Each platform UI is a thin shell that renders the view model and carries out the platform effects the core requests. Crux also defines the FFI between them: a small, fixed message-passing interface, with types and serialization generated for each shell language, so no bindings are written by hand.

## Why
- Crux enforces a clear boundary between the core and the UIs.
- The core is pure, so it's easy to test.
- The FFI is generated, not written by hand.
- Reputable teams use it in production:
  - Proton: a modular Crux architecture, with each team owning its own core shared across platform shells.
  - Photoroom: a Crux core with native UIs powers real-time collaboration (editing logic, conflict resolution, undo) on every platform they support.
  - The Thoughtworks Technology Radar listed Crux under "Assess" (April 2024).
- Sources: [Rust and Crux in the enterprise](https://content.red-badger.com/resources/rust-and-crux-in-the-enterprise-cross-platform-correct-by-design), [Thoughtworks Technology Radar: Crux](https://www.thoughtworks.com/radar/languages-and-frameworks/crux).

## Consequences
- Storage, time and, later, device sync are effects, carried out outside the Crux app. Where each one runs is a component design choice.
- The build includes a type-generation step.
- Crux is pre-1.0: production-ready, but with occasional breaking changes. Pin its version and upgrade deliberately.
