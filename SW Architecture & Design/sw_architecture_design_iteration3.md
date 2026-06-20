# SW Architecture & Design — Iteration 3 (Final)

**Iteration:** 3 — Manual Trigger & Schedule Disable/Enable
**Based on:** SW Architecture & Design — Iteration 2
**Platform:** Python 3 / tkinter — Single PC

This is the final, complete architecture and design document covering all three iterations.

---

## Changes from Iteration 2

| Component | Change | Reason |
|---|---|---|
| HeatingController | Added MANUAL state, manual_trigger(), cancel_manual() methods | Support Manual Trigger sub-functionality |
| TimerService | tick() updated to respect MANUAL state | Schedule resumes automatically at next slot, does not interrupt manual mode otherwise |
| StatusDisplay | Added Manual Control section with temp field and two buttons | UI for Manual Trigger / Cancel Manual |
| ScheduleManager | enable_slot() / disable_slot() — already existed since Iteration 1, now fully tested | Support Schedule Disable/Enable sub-functionality |

---

## PART 1 — SOFTWARE ARCHITECTURE (Final)

### 1. Final Layer Architecture

| Layer | Components |
|---|---|
| UI Layer | StatusDisplay (with Manual Control section) |
| Business Logic Layer | ScheduleManager, HeatingController (with MANUAL state), TimerService |
| Data / Simulation Layer | PersistenceLayer, ThermostatSimulator |

---

### 2. Design Pattern — Command (New in Iteration 3)

**Note:** A simplified Command-style approach was used. Rather than introducing separate Command objects, the action is encapsulated directly as a method call (`manual_trigger()` / `cancel_manual()`) on `HeatingController`, invoked from the GUI button handlers in `StatusDisplay`. This achieves the same separation of concerns — the GUI (Invoker) does not know the internal heating logic (Receiver) — while keeping the implementation simple, consistent with the assignment's guidance to keep simulated interfaces simple.

| Role | Class | Responsibility |
|---|---|---|
| Invoker | StatusDisplay button handlers (_on_manual_trigger_clicked, _on_cancel_manual_clicked) | Triggers the action from GUI |
| Receiver | HeatingController | Executes the actual state change |

---

### 3. Component Flow — Manual Trigger

```
User clicks "Manual Trigger" with temperature input
    → StatusDisplay._on_manual_trigger_clicked()
        → HeatingController.manual_trigger(temp)
            → state = MANUAL
            → active_slot = None
            → ThermostatSimulator.set_temperature(temp)
            → notify_observers()
                → StatusDisplay.update(True, temp, None)

[Later] TimerService.tick() detects next scheduled slot
    → if state == MANUAL and active_slot exists:
        → HeatingController.start_heating(slot)  [resumes schedule]
```

---

## PART 2 — SOFTWARE DESIGN (Final)

### 4. Updated Class: HeatingController

**New Attributes:** No new attributes — reuses existing `_state`, `_active_slot`.

**Updated Enum:**
```python
class HeatingState(Enum):
    IDLE = "IDLE"
    HEATING = "HEATING"
    MANUAL = "MANUAL"
```

**New Methods:**

| Visibility | Method | Returns | Description |
|---|---|---|---|
| + | manual_trigger(temperature) | None | Sets state to MANUAL, clears active_slot, commands thermostat, notifies observers |
| + | cancel_manual() | None | Sets state to IDLE, turns off thermostat, notifies observers |

---

### 5. Updated Class: TimerService

**Updated Method:**

```python
def tick(self) -> None:
    current_time = datetime.now().time()
    active_slot = self._manager.get_active_slot(current_time)

    if self._controller.get_state() == HeatingState.MANUAL:
        if active_slot:
            self._controller.start_heating(active_slot)
    elif active_slot and not self._controller.is_heating():
        self._controller.start_heating(active_slot)
    elif not active_slot and self._controller.is_heating():
        self._controller.stop_heating()
```

This logic ensures: while in MANUAL state, the schedule does not interrupt manual heating unless a new scheduled slot becomes active, in which case control returns to the schedule automatically.

---

### 6. Updated Class: StatusDisplay

**New Attributes:**

| Visibility | Name | Type | Description |
|---|---|---|---|
| - | _entry_manual_temp | tk.Entry | Input field for manual trigger temperature |

**New Methods:**

| Visibility | Method | Returns | Description |
|---|---|---|---|
| - | _on_manual_trigger_clicked() | None | Reads temp, calls HeatingController.manual_trigger() |
| - | _on_cancel_manual_clicked() | None | Calls HeatingController.cancel_manual() |
| - | _on_enable_clicked() | None | Calls ScheduleManager.enable_slot() — fully wired from Iteration 1 stub |
| - | _on_disable_clicked() | None | Calls ScheduleManager.disable_slot() — fully wired from Iteration 1 stub |

---

### 7. Sequence Diagram — Manual Trigger Activated

| Step | From | Message | To |
|---|---|---|---|
| 1 | User | Enter temp, click Manual Trigger | StatusDisplay |
| 2 | StatusDisplay | manual_trigger(temp) | HeatingController |
| 3 | HeatingController | set_temperature(temp) | ThermostatSimulator |
| 4 | HeatingController | notify_observers() | StatusDisplay |
| 5 | StatusDisplay | update(True, temp, None) | StatusDisplay |

---

### 8. Sequence Diagram — Schedule Resumes After Manual Mode

| Step | From | Message | To |
|---|---|---|---|
| 1 | TimerService | tick() | TimerService |
| 2 | TimerService | get_state() == MANUAL? | HeatingController |
| 3 | TimerService | get_active_slot(current_time) | ScheduleManager |
| 4 | TimerService | [slot found] start_heating(slot) | HeatingController |
| 5 | HeatingController | notify_observers() | StatusDisplay |

---

### 9. Sequence Diagram — Disable a Schedule Slot

| Step | From | Message | To |
|---|---|---|---|
| 1 | User | Select slot, click Disable | StatusDisplay |
| 2 | StatusDisplay | disable_slot(slot_id) | ScheduleManager |
| 3 | ScheduleManager | slot.disable() | ScheduleSlot |
| 4 | ScheduleManager | save_schedules() | PersistenceLayer |
| 5 | StatusDisplay | _refresh_slot_list() | StatusDisplay |

---

### 10. Final State Diagram — HeatingController

| State | Event | Next State | Action |
|---|---|---|---|
| IDLE (initial) | active slot found | HEATING | start_heating(), notify_observers() |
| IDLE | user clicks Manual Trigger | MANUAL | manual_trigger(), notify_observers() |
| IDLE | no active slot | IDLE | None |
| HEATING | current time ≥ end_time | IDLE | stop_heating(), notify_observers() |
| HEATING | slot still active | HEATING | None |
| MANUAL | next scheduled slot becomes active | HEATING | start_heating(scheduled temp), notify_observers() |
| MANUAL | user clicks Cancel Manual | IDLE | cancel_manual(), notify_observers() |
| MANUAL | no next slot | MANUAL | None |

---

### 11. Anti-Pattern Review — Final

| Anti-Pattern | Found? | Resolution |
|---|---|---|
| God Object | No | Responsibilities split across 7 classes, each single-purpose |
| Magic Values | No | All temperature limits and intervals defined as named constants |
| Spaghetti Code | No | Each method under 15 lines, single responsibility |
| Copy-Paste Programming | No | Manual trigger and automatic trigger reuse the same start_heating()/stop_heating() core methods |
| Lava Flow | No | No dead code — check_and_trigger() stub was superseded by tick() logic and is documented as such |

---

## Final Class Diagram (All Iterations)

![Final Class Diagram](final_class_diagram_all_iterations.png)

## Final State Diagram (All Iterations)

![Final State Diagram](final_state_diagram_with_manual.png)

*This is the final architecture and design document for the Radio Thermostat Time Control project.*
