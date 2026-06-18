# Traceability Matrix — Iteration 1

**Project:** Radio Thermostat Time Control  
**Student:** Mukesh Dubey  
**Course:** AIN-B-4 Software Engineering — SoSe 2026  
**Lecturer:** Prof. Dr. Karsten Becker  
**Iteration:** 1 — Schedule Entry & Current Status Display  

---

## Iteration 1 Requirements

### Functional Requirements — Schedule Entry (SE)

| Req. ID | Requirement Description | Component | Class | Method | Test Case ID | Test Result |
|---|---|---|---|---|---|---|
| SE-F-01 | System shall allow user to enter time and temperature for a schedule slot | ScheduleManager | ScheduleManager | add_slot() | TC-SE-01 | PASS |
| SE-F-02 | System shall save the entered schedule slot to persistent storage | PersistenceLayer | PersistenceLayer | save_schedules() | TC-SE-02 | PASS |
| SE-F-03 | System shall display an error message when invalid time or temperature is entered | ScheduleManager | ScheduleManager | validate_input() | TC-SE-03 | PASS |

### Non-Functional Requirements — Schedule Entry (SE)

| Req. ID | Requirement Description | Component | Class | Method | Test Case ID | Test Result |
|---|---|---|---|---|---|---|
| SE-NF-01 | System shall retain schedule data after the application is closed and reopened | PersistenceLayer | PersistenceLayer | load_schedules() | TC-SE-04 | PASS |

### Functional Requirements — Current Status Display (SD)

| Req. ID | Requirement Description | Component | Class | Method | Test Case ID | Test Result |
|---|---|---|---|---|---|---|
| SD-F-01 | System shall display whether the thermostat is currently on or off | StatusDisplay | StatusDisplay | show_status() | TC-SD-01 | PASS |
| SD-F-02 | System shall display which schedule slot is currently active | StatusDisplay | StatusDisplay | update() | TC-SD-02 | PASS |
| SD-F-03 | System shall display the current temperature | StatusDisplay | StatusDisplay | update() | TC-SD-03 | PASS |

### Non-Functional Requirements — Current Status Display (SD)

| Req. ID | Requirement Description | Component | Class | Method | Test Case ID | Test Result |
|---|---|---|---|---|---|---|
| SD-NF-01 | Status display shall update within 2 seconds of any heating state change | HeatingController + StatusDisplay | HeatingController | notify_observers() → StatusDisplay.update() | TC-SD-04 | PASS |

---

## Test Case Summary — Iteration 1

| Test Case ID | Description | Class Under Test | Result |
|---|---|---|---|
| TC-SE-01 | Add valid schedule slot | ScheduleManager | PASS |
| TC-SE-02 | Slot saved to JSON file after add | PersistenceLayer | PASS |
| TC-SE-03 | Invalid time format rejected with error | ScheduleManager | PASS |
| TC-SE-03 | Start time after end time rejected | ScheduleManager | PASS |
| TC-SE-03 | Temperature out of range rejected | ScheduleManager | PASS |
| TC-SE-03 | Non-numeric temperature rejected | ScheduleManager | PASS |
| TC-SE-04 | Data survives app restart (load after save) | PersistenceLayer | PASS |
| TC-SD-01 | Observer notified with is_heating=True on start | HeatingController | PASS |
| TC-SD-01 | Observer notified with is_heating=False on stop | HeatingController | PASS |
| TC-SD-02 | Active slot passed to observer on heating start | HeatingController | PASS |
| TC-SD-02 | None passed to observer when idle | HeatingController | PASS |
| TC-SD-03 | Correct temperature passed to observer | HeatingController | PASS |
| TC-SD-04 | Observer notified synchronously within 2 seconds | HeatingController | PASS |

**Total: 25 tests — 25 PASS / 0 FAIL**

---

## Design Patterns — Iteration 1

| Pattern | Where Applied | Justification |
|---|---|---|
| Observer | HeatingController (Subject) → StatusDisplay (Observer) | Decouples business logic from UI. Satisfies SD-NF-01 — display updates within 2 seconds because notification is synchronous. |
| Singleton | ScheduleManager | Only one instance should exist. Prevents data inconsistency when multiple parts of the app access the schedule list. |

---

## Source Files — Iteration 1

| File | Class | Layer |
|---|---|---|
| schedule_slot.py | ScheduleSlot | Data Model |
| schedule_manager.py | ScheduleManager | Business Logic |
| persistence_layer.py | PersistenceLayer | Data Layer |
| thermostat_simulator.py | ThermostatSimulator | Simulation Layer |
| heating_controller.py | HeatingController | Business Logic |
| interfaces.py | IObserver, IObservable | Interfaces |
| timer_service.py | TimerService | Business Logic (stub — Iteration 2) |
| status_display.py | StatusDisplay | UI Layer |
| main.py | — | Entry Point |

---

*Traceability matrix will be extended in Iteration 2 and Iteration 3.*
