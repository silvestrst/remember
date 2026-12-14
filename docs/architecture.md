# Architecture

## Overview
- Remember is a one-tap action logger for people with memory difficulties: they log actions such as taking medication and see them on a calendar.
- A Rust core ([core/](../core/design.md)) holds the logic and storage. Native UIs call it: Android ([android/](../android/design.md)) first, iOS later.
- All data stays on the phone. There is no server and no account.
- In M2, coin-cell physical buttons send presses to mains-powered hubs, and the app syncs from a hub when it's opened.
- System requirements, decisions and this doc are read in every design session. Feature requirements and component designs must comply with them, and the `design-review` skill checks that. Nothing links to them from below.
- The only links that trace down to code: each component design lists the feature requirements it implements, and tests verify feature criteria. `scripts/trace check` enforces them.

## Diagram
Dashed parts aren't built yet: iOS comes later, devices come in M2.

```mermaid
flowchart LR
  user([User])
  subgraph phone["Phone"]
    %% DEC-002, DEC-003
    android["Android UI (android/)"]
    ios["iOS UI (later)"]:::planned
    core["Rust core (core/): logic + storage"]
    android -- FFI --> core
    ios -. FFI .-> core
  end
  button["Physical button (M2)"]:::planned
  hub["Hub (M2)"]:::planned
  user -- taps --> android
  user -. presses .-> button
  %% DEC-001
  button -. BLE .-> hub
  %% DEC-004
  hub -. sync when app is opened .-> phone
  classDef planned stroke-dasharray: 4 4
```

## Decisions
- [DEC-001: Buttons communicate over Bluetooth Low Energy](decisions/001-ble-buttons.md)
- [DEC-002: Rust core with native UIs](decisions/002-rust-core-native-uis.md)
- [DEC-003: Data stays on the phone; no server or account](decisions/003-data-stays-on-phone.md)
- [DEC-004: Hubs collect presses; the app syncs when opened](decisions/004-hubs-collect-presses.md)
- [DEC-005: Use Crux for the core and UI shells](decisions/005-crux-core-and-shells.md)
