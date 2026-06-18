# SW Architecture & Design — Iteration 1

**Project:** Radio Thermostat Time Control  
**Iteration:** 1 — Schedule Entry & Current Status Display  
**Platform:** Python 3 / tkinter — Single PC  

---

## PART 1 — SOFTWARE ARCHITECTURE

### 1. System Boundary

| Inside System | Outside System |
|---|---|
| ScheduleManager | Physical thermostat hardware (simulated) |
| HeatingController | Operating system clock (input) |
| TimerService | User (interacts via GUI) |
| StatusDisplay | File system (JSON storage) |
| PersistenceLayer | |
| ThermostatSimulator | |

---

### 2. Layer Architecture

| Layer | Components | Responsibility |
|---|---|---|
| UI Layer | StatusDisplay | tkinter GUI — user interaction and status display |
| Business Logic Layer | ScheduleManager, HeatingController, TimerService (stub) | All business rules — manage schedules, control heating, notify UI |
| Data / Simulation Layer | PersistenceLayer, ThermostatSimulator | JSON storage and hardware simulation |

---

### 3. Component Responsibilities

| Component | Responsibility |
|---|---|
| ScheduleManager | Stores, validates, enables and disables schedule slots. Singleton pattern. |
| HeatingController | Decides heating on/off. Notifies observers on state change. Observer Subject. |
| TimerService | Polls OS clock every second. Triggers HeatingController. Stub in Iteration 1. |
| StatusDisplay | Renders GUI. Implements IObserver — updates when notified by HeatingController. |
| PersistenceLayer | Reads/writes schedule data to JSON file on disk. |
| ThermostatSimulator | Simulates physical thermostat hardware. Accepts temperature commands. |

---

### 4. Design Patterns

| Pattern | Applied To | Justification |
|---|---|---|
| Observer | HeatingController → StatusDisplay | Decouples UI from business logic. Satisfies 2-second update NFR (SD-NF-01). |
| Singleton | ScheduleManager | Only one instance should exist — prevents data inconsistency across the app. |

---

## PART 2 — SOFTWARE DESIGN

### 5. Class: ScheduleSlot

**Responsibility:** Represents a single heating schedule entry.

**Attributes:**

| Visibility | Name | Type | Description |
|---|---|---|---|
| + | slot_id | int | Unique identifier |
| + | start_time | datetime.time | Heating start time |
| + | end_time | datetime.time | Heating end time |
| + | temperature | float | Target temperature in Celsius |
| + | enabled | bool | Whether slot is active (default: True) |

**Methods:**

| Visibility | Method | Returns | Description |
|---|---|---|---|
| + | is_active(current_time) | bool | True if enabled AND time within [start_time, end_time) |
| + | enable() | None | Sets enabled = True |
| + | disable() | None | Sets enabled = False |
| + | to_dict() | dict | Converts to JSON-serialisable dict |
| + | from_dict(data) [classmethod] | ScheduleSlot | Creates object from dict |

---

### 6. Class: ScheduleManager *(Singleton)*

**Responsibility:** Manages all schedule slots. Single instance enforced.

**Attributes:**

| Visibility | Name | Type | Description |
|---|---|---|---|
| - | _instance | ScheduleManager | Singleton instance (class variable) |
| - | _slots | List[ScheduleSlot] | All schedule slots |
| - | _persistence | PersistenceLayer | For save/load operations |
| - | _next_id | int | Auto-incrementing ID counter |
| + | MIN_TEMP | float = 5.0 | Minimum temperature constant |
| + | MAX_TEMP | float = 30.0 | Maximum temperature constant |

**Methods:**

| Visibility | Method | Returns | Description |
|---|---|---|---|
| + | get_instance() [classmethod] | ScheduleManager | Returns or creates Singleton instance |
| + | validate_input(start, end, temp) | tuple[bool, str] | Validates raw string inputs from GUI |
| + | add_slot(start, end, temp) | tuple[bool, str] | Validates and adds new slot. Saves to disk. |
| + | remove_slot(slot_id) | bool | Removes slot by ID |
| + | enable_slot(slot_id) | bool | Enables a disabled slot |
| + | disable_slot(slot_id) | bool | Disables a slot without deleting |
| + | get_active_slot(current_time) | ScheduleSlot \| None | Returns slot active at current_time or None |
| + | get_all_slots() | List[ScheduleSlot] | Returns all slots |
| + | save() | None | Persists slots to JSON |
| + | load() | None | Loads slots from JSON |

---

### 7. Class: PersistenceLayer

**Responsibility:** Reads and writes schedule data to a JSON file.

**Attributes:**

| Visibility | Name | Type | Description |
|---|---|---|---|
| + | file_path | str | Absolute path to JSON file |

**Methods:**

| Visibility | Method | Returns | Description |
|---|---|---|---|
| + | save_schedules(slots) | None | Writes slots to JSON file |
| + | load_schedules() | List[ScheduleSlot] | Reads slots from JSON. Returns [] if missing. |

---

### 8. Class: ThermostatSimulator

**Responsibility:** Simulates physical thermostat hardware.

**Attributes:**

| Visibility | Name | Type | Description |
|---|---|---|---|
| + | MIN_TEMP | float = 5.0 | Minimum temperature constant |
| + | MAX_TEMP | float = 30.0 | Maximum temperature constant |
| - | _is_heating | bool | Currently heating or not |
| - | _current_temperature | float | Simulated room temperature |
| - | _target_temperature | float | Last commanded target temperature |

**Methods:**

| Visibility | Method | Returns | Description |
|---|---|---|---|
| + | set_temperature(temp) | None | Commands heating. Clamps to [MIN, MAX]. |
| + | turn_off() | None | Stops heating |
| + | is_heating() | bool | True if currently heating |
| + | get_current_temperature() | float | Current simulated temperature |
| + | get_status() | dict | Returns is_heating, current_temp, target_temp |

---

### 9. Class: HeatingController *(Observer Subject)*

**Responsibility:** Controls heating state. Notifies observers on state change.

**Attributes:**

| Visibility | Name | Type | Description |
|---|---|---|---|
| - | _thermostat | ThermostatSimulator | Hardware reference |
| - | _state | HeatingState | IDLE or HEATING (Enum) |
| - | _active_slot | ScheduleSlot \| None | Currently active slot |
| - | _observers | List[IObserver] | Registered observers |

**Methods:**

| Visibility | Method | Returns | Description |
|---|---|---|---|
| + | register_observer(observer) | None | Adds observer to list |
| + | remove_observer(observer) | None | Removes observer |
| + | notify_observers() | None | Calls update() on all observers |
| + | start_heating(slot) | None | Sets HEATING state, commands thermostat, notifies |
| + | stop_heating() | None | Sets IDLE state, turns off thermostat, notifies |
| + | check_and_trigger(current_time) | None | Evaluates schedule vs time. Stub in Iteration 1. |
| + | get_state() | HeatingState | Returns current state |
| + | is_heating() | bool | True if state is HEATING |

---

### 10. Class: StatusDisplay *(Observer)*

**Responsibility:** tkinter GUI. Implements IObserver. Updates on notification.

**Key Attributes:**

| Visibility | Name | Type | Description |
|---|---|---|---|
| - | _root | tk.Tk | Root window |
| - | _controller | HeatingController | For observer registration |
| - | _manager | ScheduleManager | For schedule operations |
| - | _lbl_state | tk.Label | Shows HEATING / IDLE |
| - | _lbl_temp | tk.Label | Shows temperature |
| - | _lbl_slot | tk.Label | Shows active slot |
| + | COLOUR_HEATING | str = '#FF6B35' | Heating state colour |
| + | COLOUR_IDLE | str = '#4CAF50' | Idle state colour |

**Key Methods:**

| Visibility | Method | Returns | Description |
|---|---|---|---|
| + | update(is_heating, temperature, active_slot) | None | IObserver — schedules GUI refresh on main thread |
| - | _on_save_clicked() | None | Handles Save button — calls manager.add_slot() |
| - | _on_delete_clicked() | None | Handles Delete button |
| - | _on_enable_clicked() | None | Handles Enable button |
| - | _on_disable_clicked() | None | Handles Disable button |
| - | _refresh_slot_list() | None | Repopulates Treeview with current slots |
| + | show_status() | None | Manual display refresh |

---

## Class Diagram

![Class Diagram](class_diagram_iteration1.png)

### 11. Object Relationships

| From | To | Type | Multiplicity |
|---|---|---|---|
| ScheduleManager | ScheduleSlot | Composition | 1 to 0..* |
| ScheduleManager | PersistenceLayer | Dependency | 1 to 1 |
| HeatingController | ThermostatSimulator | Association | 1 to 1 |
| HeatingController | IObserver (StatusDisplay) | Observer Pattern | 1 to 1..* |
| TimerService | HeatingController | Dependency | 1 to 1 |
| StatusDisplay | ScheduleManager | Dependency | 1 to 1 |

---

### 12. Sequence Diagram — Save Schedule Slot

| Step | From | Message | To |
|---|---|---|---|
| 1 | User | Enter time + temp, click Save | StatusDisplay |
| 2 | StatusDisplay | add_slot(start, end, temp) | ScheduleManager |
| 3 | ScheduleManager | validate_input() | ScheduleManager |
| 4a | ScheduleManager | [valid] ScheduleSlot(...) | ScheduleSlot |
| 4b | ScheduleManager | [invalid] return error | StatusDisplay |
| 5 | ScheduleManager | save_schedules(slots) | PersistenceLayer |
| 6 | StatusDisplay | show confirmation | User |

---

### 13. Sequence Diagram — Observer Notification

| Step | From | Message | To |
|---|---|---|---|
| 1 | HeatingController | start_heating(slot) | HeatingController |
| 2 | HeatingController | set_temperature(temp) | ThermostatSimulator |
| 3 | HeatingController | notify_observers() | All IObservers |
| 4 | StatusDisplay | update(is_heating, temp, slot) | StatusDisplay |
| 5 | StatusDisplay | root.after(0, _update_status_panel) | tkinter main thread |

---

### 14. State Diagram — HeatingController

| State | Event | Next State | Action |
|---|---|---|---|
| IDLE (initial) | Active slot found at current time | HEATING | start_heating(slot), notify_observers() |
| IDLE | No active slot | IDLE | None |
| HEATING | current time >= slot end_time | IDLE | stop_heating(), notify_observers() |
| HEATING | Slot still active | HEATING | None |

> MANUAL state added in Iteration 3.

## State Diagram

![State Diagram](state_diagram_heating_controller.png)
---

*Document will be refined in Iteration 2 and Iteration 3.*
