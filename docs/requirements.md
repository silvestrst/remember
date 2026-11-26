# System requirements

## Functional
| ID | Requirement |
|---|---|
| SYS-01 | When the user taps an action, the system shall record it with the current date and time. |
| SYS-02 | The system shall show on its main screen which actions have been recorded today. |
| SYS-03 | The system shall let the user delete a recorded entry. |
| SYS-04 | The system shall let the user, or someone setting the app up for them, add, rename and remove actions, and configure how each action behaves and looks. |
| SYS-05 | When the user selects a day, week or month in the calendar, the system shall show every action recorded in that period. |
| SYS-06 | When the user requests an export, the system shall produce a file containing every recorded entry with its date and time. |
| SYS-07 | Where colour thresholds are set for an action, the system shall show the action in the colour for the number of times it has been recorded that day. |
| SYS-08 | Where a reminder time is set for an action, if the action has not been recorded that day by that time, then the system shall notify the user within 1 minute. |
| SYS-09 | Where physical buttons are in use, when the user presses a physical button, the system shall record the button's action with the date and time of the press. |
| SYS-10 | Where physical buttons are in use, the system shall let the user assign each physical button to one of their actions. |
| SYS-11 | Where physical buttons are in use, the system shall warn the user at least 2 weeks before a physical button's battery runs out. |

## Non-functional
| ID | Requirement |
|---|---|
| SYS-12 | The system shall be available on Android. |
| SYS-13 | The system shall be available on iOS. |
| SYS-14 | The system shall keep all data on the phone, except in the phone platform's own backup. |
| SYS-15 | If the app is closed or the phone restarts, then the system shall lose no recorded entries. |
| SYS-16 | Where physical buttons are in use, the system shall run for at least 6 months without device maintenance. |
| SYS-17 | Where physical buttons are in use, while the app is closed, the system shall capture button presses without the app running in the background. |
| SYS-18 | Where physical buttons are in use, when the app is opened, the system shall show presses made while it was closed within 5 s. |
| SYS-19 | Where physical buttons are in use, if the app is not opened for up to 30 days, then the system shall lose no button presses. |

## Usage assumptions
- Up to 50 presses per physical button per day.
- The app may be set up by someone other than the user (for example a carer), who personalizes the actions for them.
