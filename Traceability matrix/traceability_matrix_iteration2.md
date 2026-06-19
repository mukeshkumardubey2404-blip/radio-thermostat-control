# Traceability Matrix — Iteration 2

**Iteration:** 2 — Automatic Heating Trigger & Refined Status Display
**Note:** Includes all Iteration 1 rows plus new Iteration 2 rows.

---

## Iteration 1 Requirements (carried forward)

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

## Iteration 2 Requirements (new)

| Req. ID | Requirement | Component | Class / Method | Test Case ID | Result |
|---|---|---|---|---|---|
| AH-F-01 | Start heating when time matches scheduled time | TimerService + HeatingController | tick() → start_heating() | TC-AH-01 | PASS |
| AH-F-02 | Stop heating when time reaches end time | TimerService + HeatingController | tick() → stop_heating() | TC-AH-02 | PASS |
| AH-F-03 | Remain idle when no active schedule | HeatingController | tick() → no action | TC-AH-03 | PASS |
| AH-NF-01 | Start automatically within 2 seconds | TimerService | tick() | TC-AH-04 | PASS |
| AH-F-04 | Disabled slot does not trigger heating | ScheduleManager + TimerService | get_active_slot() → tick() | TC-AH-05 | PASS |

---

## Test Summary — Iteration 2

| Iteration | Tests | Passed | Failed |
|---|---|---|---|
| Iteration 1 | 25 | 25 | 0 |
| Iteration 2 (new) | 5 | 5 | 0 |
| **Total** | **30** | **30** | **0** |

---

## Design Patterns — Iteration 2

| Pattern | Where Applied | Change from Iteration 1 |
|---|---|---|
| Observer | HeatingController → StatusDisplay | Extended — TimerService now triggers HeatingController which notifies StatusDisplay |
| Singleton | ScheduleManager | No change |

---

*Traceability matrix will be extended in Iteration 3.*
