# Planning — Iteration 1

## Sub-functionalities
- Schedule Entry
- Current Status Display

## Requirements Covered
- SE-F-01: Allow user to enter time and temperature
- SE-F-02: Save the entered schedule slot
- SE-F-03: Display error for invalid input
- SE-NF-01: Retain data after app closes
- SD-F-01: Show thermostat on/off state
- SD-F-02: Display active schedule slot
- SD-F-03: Display current temperature
- SD-NF-01: Update display within 2 seconds

## Design Patterns
- Observer: HeatingController notifies StatusDisplay
- Singleton: ScheduleManager single instance

## Platform
Python 3 / tkinter — single PC

## Goal
Deliver a working app where user can add schedule slots and see current status.
