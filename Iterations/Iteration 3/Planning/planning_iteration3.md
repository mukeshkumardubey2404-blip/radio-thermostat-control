# Planning — Iteration 3

## Sub-functionalities
- Manual Trigger
- Schedule Disable/Enable

## Requirements Covered
- MT-F-01: Allow user to manually start heating
- MT-F-02: Cancel manual mode and return to IDLE
- MT-F-03: Schedule resumes at next scheduled slot
- MT-NF-01: Manual trigger notifies display immediately
- DE-F-01: Allow user to disable a schedule slot
- DE-F-02: Allow user to enable a disabled schedule slot
- DE-F-03: Disabled slot never treated as active
- DE-NF-01: Disable/Enable persists to disk

## Design Patterns
- Command (simplified): Manual Trigger encapsulated as method call from GUI to HeatingController

## Changes from Iteration 2
- Add MANUAL state to HeatingController
- Add manual_trigger() and cancel_manual() methods
- Update TimerService.tick() to respect MANUAL state
- Wire Enable/Disable buttons in StatusDisplay (stubbed since Iteration 1)

## Goal
Complete all 5 sub-functionalities with full working software and test coverage.
