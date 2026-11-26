# DEC-004: Hubs collect presses; the app syncs when opened

- **Status:** accepted
- **Driven by:** [SYS-17](../requirements.md), [SYS-18](../requirements.md), [SYS-19](../requirements.md)

## Decision
Buttons send presses to a mains-powered or an alternative power source powered hub, which stores them. The phone doesn't listen in the background; when the app is opened, it syncs from the hub.

## Why
- Presses are captured without the app running in the background ([SYS-17](../requirements.md)).
- Opening the app is enough to fetch presses made while it was closed ([SYS-18](../requirements.md)).
- The hub keeps presses until the app is next opened ([SYS-19](../requirements.md)).

## Consequences
- Presses appear only after a sync.
- Entries arrive late and out of order, with device timestamps. So every entry carries a source and a dedupe key from M1 on, and M2 needs no data migration.
- Hubs need mains power and enough storage to hold presses for [SYS-19](../requirements.md).
- Hubs hold presses only until they are synced to the phone, which keeps [SYS-14](../requirements.md) true.
