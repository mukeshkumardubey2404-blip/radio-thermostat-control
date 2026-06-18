# Planning — Iteration 2

## Sub-functionalities
- Automatic Heating Trigger
- Refine Current Status Display

## Requirements Covered
- AH-F-01: Start heating when time matches scheduled time
- AH-F-02: Stop heating when time reaches end time
- AH-F-03: Remain idle when no active schedule
- AH-NF-01: Start automatically within 2 seconds of scheduled time

## Changes from Iteration 1
- Implement TimerService.tick() — was stub in Iteration 1
- Wire TimerService to HeatingController
- HeatingController now controls heating based on schedule

## Design Patterns
- Observer (extended): TimerService triggers HeatingController which notifies StatusDisplay

## Goal
Deliver working automatic heating that starts and stops without user intervention.
