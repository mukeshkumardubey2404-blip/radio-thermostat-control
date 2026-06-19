# SW Architecture & Design — Iteration 2

**Iteration:** 2 — Automatic Heating Trigger & Refined Status Display
**Based on:** SW Architecture & Design — Iteration 1
**Platform:** Python 3 / tkinter — Single PC

---

## Changes from Iteration 1

| Component | Change | Reason |
|---|---|---|
| TimerService | tick() fully implemented | Automatic heating trigger now active |
| HeatingController | check_and_trigger() remains stub — trigger logic moved to tick() | Cleaner separation — TimerService owns the decision loop |
| StatusDisplay | No changes needed | Observer pattern already handles live updates |
| ScheduleManager | No changes | Working correctly from Iteration 1 |
| PersistenceLayer | No changes | Working correctly from Iteration 1 |
| ThermostatSimulator | No changes | Working correctly from Iteration 1 |

---

## PART 1 — SOFTWARE ARCHITECTURE

### 1. Layer Architecture (Updated)

| Layer | Components | Changes in Iteration 2 |
|---|---|---|
| UI Layer | StatusDisplay | No change — Observer pattern already handles live updates |
| Business Logic Layer | ScheduleManager, HeatingController, **TimerService (now active)** | TimerService.tick() now fully implemented |
| Data / Simulation Layer | PersistenceLayer, ThermostatSimulator | No change |

---

### 2. Component Flow — Automatic Heating Trigger

```
TimerService.tick() [every 1 second]
    → ScheduleManager.get_active_slot(current_time)
        → returns ScheduleSlot or None
    → HeatingController.start_heating(slot)  [if slot active and not heating]
        → ThermostatSimulator.set_temperature(temp)
        → notify_observers()
            → StatusDisplay.update(is_heating, temp, slot)
    → HeatingController.stop_heating()  [if no slot and currently heating]
        → ThermostatSimulator.turn_off()
        → notify_observers()
            → StatusDisplay.update(is_heating, temp, None)
```

---

### 3. Design Pattern — Observer (Extended)

| Item | Iteration 1 | Iteration 2 |
|---|---|---|
| Trigger | Manual call to start_heating() | TimerService.tick() drives state changes |
| Subject | HeatingController | HeatingController (unchanged) |
| Observer | StatusDisplay | StatusDisplay (unchanged) |
| NFR satisfied | SD-NF-01: update within 2s | AH-NF-01: start within 2s + SD-NF-01 |

---

## PART 2 — SOFTWARE DESIGN

### 4. Updated Class: TimerService

**Change:** `tick()` method fully implemented.

**Attributes:** No change from Iteration 1.

**Updated Method:**

| Visibility | Method | Returns | Description |
|---|---|---|---|
| + | tick() | None | Gets current time, checks active slot, calls start_heating() or stop_heating() |

**Implementation:**
```python
def tick(self) -> None:
    current_time = datetime.now().time()
    active_slot = self._manager.get_active_slot(current_time)
    if active_slot and not self._controller.is_heating():
        self._controller.start_heating(active_slot)
    elif not active_slot and self._controller.is_heating():
        self._controller.stop_heating()
```

---

### 5. Sequence Diagram — Automatic Heating Trigger

| Step | From | Message | To | Notes |
|---|---|---|---|---|
| 1 | Background thread | _run_loop() | TimerService | Runs every 1 second |
| 2 | TimerService | tick() | TimerService | Called every POLL_INTERVAL_SECONDS |
| 3 | TimerService | get_active_slot(current_time) | ScheduleManager | Returns slot or None |
| 4a | TimerService | [slot active, not heating] start_heating(slot) | HeatingController | State → HEATING |
| 4b | TimerService | [no slot, heating] stop_heating() | HeatingController | State → IDLE |
| 5 | HeatingController | set_temperature(temp) | ThermostatSimulator | Hardware command |
| 6 | HeatingController | notify_observers() | StatusDisplay | Observer notification |
| 7 | StatusDisplay | update(is_heating, temp, slot) | StatusDisplay | GUI updates within 2s |

---

### 6. State Diagram — HeatingController (Iteration 2)

| State | Event | Next State | Action |
|---|---|---|---|
| IDLE (initial) | tick(): active slot found | HEATING | start_heating(slot), notify_observers() |
| IDLE | tick(): no active slot | IDLE | None |
| HEATING | tick(): current time ≥ end_time | IDLE | stop_heating(), notify_observers() |
| HEATING | tick(): slot still active | HEATING | None |

> MANUAL state added in Iteration 3.

---

### 7. Anti-Pattern Check — Iteration 2

| Anti-Pattern | Found? | Resolution |
|---|---|---|
| God Object | No | HeatingController only manages state. TimerService owns the trigger loop. |
| Magic Values | No | POLL_INTERVAL_SECONDS = 1 defined as constant |
| Spaghetti Code | No | tick() is 5 lines, clean and readable |
| Tab/Space mixing | Yes — fixed | Used Python expandtabs to convert tabs to spaces in timer_service.py |

---

*Document will be refined in Iteration 3.*
