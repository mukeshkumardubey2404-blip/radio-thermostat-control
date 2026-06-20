# Traceability Matrix — Iteration 3 (Final, Cumulative)

**Iteration:** 3 — Manual Trigger & Schedule Disable/Enable
**Note:** This matrix is cumulative — includes all requirements from Iterations 1, 2, and 3.

---

## Iteration 1 Requirements

| Req. ID | Requirement | Component | Class / Method | Test Case ID | Result |
|---|---|---|---|---|---|
| SE-F-01 | Allow user to enter time and temperature | ScheduleManager | add_slot() | TC-SE-01 | PASS |
| SE-F-02 | Save the entered schedule slot | PersistenceLayer | save_schedules() | TC-SE-02 | PASS |
| SE-F-03 | Display error for invalid input | ScheduleManager | validate_input() | TC-SE-03 | PASS |
| SE-NF-01 | Retain data after app closes | PersistenceLayer | load_schedules() | TC-SE-04 | PASS |
| SD-F-01 | Show thermostat on/off state | StatusDisplay | show_status() | TC-SD-01 | PASS |
| SD-F-02 | Display active schedule slot | StatusDisplay | update() | TC-SD-02 | PASS |
| SD-F-03 | Display current temperature | StatusDisplay | update() | TC-SD-03 | PASS |
| SD-NF-01 | Update display within 2 seconds | HeatingController + StatusDisplay | notify_observers() → update() | TC-SD-04 | PASS |

---

## Iteration 2 Requirements

| Req. ID | Requirement | Component | Class / Method | Test Case ID | Result |
|---|---|---|---|---|---|
| AH-F-01 | Start heating when time matches scheduled time | TimerService + HeatingController | tick() → start_heating() | TC-AH-01 | PASS |
| AH-F-02 | Stop heating when time reaches end time | TimerService + HeatingController | tick() → stop_heating() | TC-AH-02 | PASS |
| AH-F-03 | Remain idle when no active schedule | HeatingController | tick() → no action | TC-AH-03 | PASS |
| AH-NF-01 | Start automatically within 2 seconds | TimerService | tick() | TC-AH-04 | PASS |
| AH-F-04 | Disabled slot does not trigger heating | ScheduleManager + TimerService | get_active_slot() → tick() | TC-AH-05 | PASS |

---

## Iteration 3 Requirements (new)

| Req. ID | Requirement | Component | Class / Method | Test Case ID | Result |
|---|---|---|---|---|---|
| MT-F-01 | Allow user to manually start heating at a chosen temperature | HeatingController | manual_trigger() | TC-MT-01 | PASS |
| MT-F-02 | Cancel manual mode and return to IDLE | HeatingController | cancel_manual() | TC-MT-02 | PASS |
| MT-F-03 | Schedule resumes automatically at next scheduled slot after manual mode | TimerService + HeatingController | tick() → start_heating() | TC-MT-04 (covered via TestAutomaticHeating + TimerService logic) | PASS |
| MT-NF-01 | Manual trigger notifies Status Display immediately | HeatingController + StatusDisplay | notify_observers() | TC-MT-03 | PASS |
| DE-F-01 | Allow user to disable a saved schedule slot | ScheduleManager | disable_slot() | TC-DE-01 | PASS |
| DE-F-02 | Allow user to enable a disabled schedule slot | ScheduleManager | enable_slot() | TC-DE-02 | PASS |
| DE-F-03 | Disabled slot is never treated as active | ScheduleManager | get_active_slot() | TC-DE-03 | PASS |
| DE-NF-01 | Disable/Enable change persists to disk | ScheduleManager + PersistenceLayer | save_schedules() | TC-DE-04 | PASS |

---

## Final Test Summary — All Iterations

| Iteration | Sub-functionalities | Tests | Passed | Failed |
|---|---|---|---|---|
| Iteration 1 | Schedule Entry, Current Status Display | 25 | 25 | 0 |
| Iteration 2 | Automatic Heating Trigger, Refined Status Display | 5 | 5 | 0 |
| Iteration 3 | Manual Trigger, Schedule Disable/Enable | 9 | 9 | 0 |
| **Total** | **All 5 sub-functionalities** | **39** | **39** | **0** |

---

## Design Patterns — Final Summary

| Pattern | Iteration Introduced | Where Applied |
|---|---|---|
| Observer | 1 | HeatingController (Subject) → StatusDisplay (Observer) |
| Singleton | 1 | ScheduleManager — single instance enforced |
| Command (simplified) | 3 | Manual Trigger — GUI (Invoker) → HeatingController.manual_trigger() (Receiver) |

---

*This is the final, complete traceability matrix for the Radio Thermostat Time Control project.*
