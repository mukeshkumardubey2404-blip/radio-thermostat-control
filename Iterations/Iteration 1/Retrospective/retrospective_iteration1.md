# Retrospective — Iteration 1

## What went well
- Schedule Entry implemented and working
- Data persists correctly after app restart
- Observer pattern working — StatusDisplay updates on state change
- 25/25 unit tests passing

## What needs improvement
- TimerService tick() is a stub — automatic trigger not yet active
- Enable/Disable buttons are stubs — wired in Iteration 3

## Changes carried into Iteration 2
- Implement HeatingController.check_and_trigger()
- Wire TimerService.tick() to call HeatingController
- Inject ScheduleManager into HeatingController

## Baseline
- Git tag: v1.0-iteration1
