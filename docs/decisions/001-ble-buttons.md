# DEC-001: Buttons communicate over Bluetooth Low Energy

- **Status:** accepted
- **Driven by:** [SYS-16](../requirements.md)

## Decision
Physical buttons send presses over Bluetooth Low Energy (BLE).

## Why
- BLE can run for months on a coin cell, which [SYS-16](../requirements.md) needs.
- Phones support BLE natively, with no extra hardware.

## Consequences
- Whatever receives presses must be within BLE range of each button.
