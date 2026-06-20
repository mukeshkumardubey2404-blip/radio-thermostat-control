# Requirements Specification

**Project:** Radio Thermostat Time Control
**Course:** AIN-B-4 Software Engineering — SoSe 2026

---

## 1. Customer Specification

The customer wants a software system to control a radio thermostat by scheduling heating periods in advance. The system shall allow the user to define multiple time-based heating schedules, view the current heating status, manually override the schedule when needed, and temporarily disable individual schedules without deleting them.

Since no physical hardware is available, the thermostat hardware shall be simulated in software. The entire system shall run on a single PC.

---

## 2. Functional Requirements

### 2.1 Schedule Entry (Iteration 1)

| ID | Requirement |
|---|---|
| SE-F-01 | The system shall allow the user to enter a start time, end time, and target temperature for a schedule slot. |
| SE-F-02 | The system shall save the entered schedule slot to persistent storage. |
| SE-F-03 | The system shall display an error message when invalid time or temperature values are entered. |

### 2.2 Current Status Display (Iteration 1)

| ID | Requirement |
|---|---|
| SD-F-01 | The system shall display whether the thermostat is currently heating or idle. |
| SD-F-02 | The system shall display which schedule slot, if any, is currently active. |
| SD-F-03 | The system shall display the current temperature. |

### 2.3 Automatic Heating Trigger (Iteration 2)

| ID | Requirement |
|---|---|
| AH-F-01 | The system shall automatically start heating when the current time matches an enabled schedule slot. |
| AH-F-02 | The system shall automatically stop heating when the current time reaches the end of the active schedule slot. |
| AH-F-03 | The system shall remain idle when no schedule slot is active. |
| AH-F-04 | A disabled schedule slot shall not trigger automatic heating. |

### 2.4 Manual Trigger (Iteration 3)

| ID | Requirement |
|---|---|
| MT-F-01 | The system shall allow the user to manually start heating at a chosen temperature, regardless of the schedule. |
| MT-F-02 | The system shall allow the user to cancel manual heating and return to idle. |
| MT-F-03 | The system shall automatically resume the schedule when the next scheduled slot becomes active, even if manual mode was active. |

### 2.5 Schedule Disable/Enable (Iteration 3)

| ID | Requirement |
|---|---|
| DE-F-01 | The system shall allow the user to disable a saved schedule slot without deleting it. |
| DE-F-02 | The system shall allow the user to re-enable a previously disabled schedule slot. |
| DE-F-03 | A disabled schedule slot shall never be treated as active. |

---

## 3. Non-Functional Requirements

| ID | Requirement |
|---|---|
| SE-NF-01 | The system shall retain schedule data after the application is closed and reopened. |
| SD-NF-01 | The status display shall update within 2 seconds of any heating state change. |
| AH-NF-01 | Automatic heating shall start within 2 seconds of the scheduled time being reached. |
| MT-NF-01 | The status display shall update within 2 seconds of a manual trigger action. |
| DE-NF-01 | Any change to a schedule's enabled/disabled state shall persist to disk immediately. |

---

## 4. System Constraints

- The system shall run entirely on a single PC, as no dedicated hardware is provided.
- The physical thermostat hardware shall be simulated in software.
- The system shall be implemented in Python 3 with a tkinter graphical user interface.

---

## 5. Out of Scope

- System and acceptance testing (per assignment instructions, not required).
- Multi-user support.
- Network or remote control of the thermostat.
- Integration with real thermostat hardware.
