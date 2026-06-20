"""
heating_controller.py
---------------------
Radio Thermostat Time Control — Iteration 1 (stub) / Iteration 2 (full)
Class: HeatingController

Controls heating state and notifies registered observers on change.

Design Pattern: Observer (Subject/IObservable)
  HeatingController is the Subject.
  StatusDisplay is the ConcreteObserver.

State Machine (Iteration 1 — IDLE and HEATING):
  IDLE     → HEATING  : active slot found at current time
  HEATING  → IDLE     : slot end_time reached
  (MANUAL state added in Iteration 3)

Traceability: AH-F-01, AH-F-02, AH-F-03, AH-NF-01, SD-NF-01
"""

from enum import Enum
from typing import List, Optional

from interfaces import IObservable, IObserver
from thermostat_simulator import ThermostatSimulator


class HeatingState(Enum):
    """Discrete states of the HeatingController state machine."""
    IDLE = "IDLE"
    HEATING = "HEATING"
    MANUAL = "MANUAL"


class HeatingController(IObservable):
    """
    Core business logic for heating control.

    Iteration 1: Observer pattern wired up; state machine defined.
                 check_and_trigger() is a stub — called by TimerService
                 in Iteration 2.
    """

    def __init__(self, thermostat: ThermostatSimulator):
        self._thermostat = thermostat
        self._state: HeatingState = HeatingState.IDLE
        self._active_slot = None
        self._observers: List[IObserver] = []

    # ── Observer pattern ──────────────────────────────────────────────

    def register_observer(self, observer: IObserver) -> None:
        """Register an observer to receive state change notifications."""
        if observer not in self._observers:
            self._observers.append(observer)

    def remove_observer(self, observer: IObserver) -> None:
        """Unregister an observer."""
        if observer in self._observers:
            self._observers.remove(observer)

    def notify_observers(self) -> None:
        """
        Notify all registered observers of current state.
        Called synchronously — guarantees update within 2 seconds
        when combined with 1-second timer tick.

        Traceability: SD-NF-01
        """
        status = self._thermostat.get_status()
        for observer in self._observers:
            observer.update(
                is_heating=status["is_heating"],
                temperature=status["current_temperature"],
                active_slot=self._active_slot,
            )

    # ── State machine ─────────────────────────────────────────────────

    def start_heating(self, slot) -> None:
        """
        Transition to HEATING state.
        Commands the thermostat and notifies observers.

        Traceability: AH-F-01
        """
        self._active_slot = slot
        self._state = HeatingState.HEATING
        self._thermostat.set_temperature(slot.temperature)
        self.notify_observers()

    def stop_heating(self) -> None:
        """
        Transition to IDLE state.
        Commands the thermostat off and notifies observers.

        Traceability: AH-F-02
        """
        self._active_slot = None
        self._state = HeatingState.IDLE
        self._thermostat.turn_off()
        self.notify_observers()

    def manual_trigger(self, temperature: float) -> None:
        """
        Transition to MANUAL state.
        User manually starts heating at given temperature.
        Schedule resumes at next scheduled slot.

        Traceability: MT-F-01
        """
        self._state = HeatingState.MANUAL
        self._active_slot = None
        self._thermostat.set_temperature(temperature)
        self.notify_observers()

    def cancel_manual(self) -> None:
        """
        Cancel manual mode and return to IDLE.
        TimerService will pick up next scheduled slot automatically.

        Traceability: MT-F-02
        """
        self._state = HeatingState.IDLE
        self._thermostat.turn_off()
        self.notify_observers()

    def check_and_trigger(self, current_time) -> None:
        """
        Evaluate current time against schedules and change state if needed.

        Called every second by TimerService (Iteration 2).
        In Iteration 1 this stub can be called directly in tests.

        Traceability: AH-F-01, AH-F-02, AH-F-03
        """
        # TODO (Iteration 2): inject ScheduleManager here
        # For Iteration 1 the method exists but is not yet wired
        # to TimerService — tested manually or via unit tests.
        pass

    # ── Status queries ────────────────────────────────────────────────

    def get_state(self) -> HeatingState:
        """Return the current heating state."""
        return self._state

    def get_active_slot(self):
        """Return the currently active ScheduleSlot or None."""
        return self._active_slot

    def is_heating(self) -> bool:
        """Convenience method — True if state is HEATING."""
        return self._state == HeatingState.HEATING
