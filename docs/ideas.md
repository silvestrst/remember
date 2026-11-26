# Ideas and open questions

A parking place so things aren't forgotten. Not read unless asked, and ignored by the trace tooling. An item enters the work only when it's promoted to the roadmap, a decision or a requirement, or it's dropped.

## M1: Android-only standalone app
- Which further per-action behaviours, beyond colour thresholds and reminders?

## M2: Buttons and hubs
- Should presses also appear live while the app is open?
- Button clock: RTC, or time relative to the press?
- Design note: keep device handling in one app module that emits plain "press happened" events, so the hardware can change without touching the rest of the app.

## Unscheduled
- iOS app: the requirement exists ([SYS-13](requirements.md)), but no feature cites it yet. When?
- History sharing via a hub or a web server (would mean revisiting "data stays on the phone").
