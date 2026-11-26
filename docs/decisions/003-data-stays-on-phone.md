# DEC-003: Data stays on the phone; no server or account

- **Status:** accepted
- **Driven by:** [SYS-14](../requirements.md)

## Decision
All data is stored on the phone. There is no server, no account and no network service.

## Why
It meets [SYS-14](../requirements.md) directly, with no server to run or secure.

## Consequences
- The app works offline.
- The phone platform's own backup may hold a copy, which [SYS-14](../requirements.md) allows.
- Export is the user's other way to keep a copy.
- Sharing history between people or phones would need a new decision.
