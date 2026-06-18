"""
interfaces.py
-------------
Radio Thermostat Time Control — Iteration 1
Abstract interfaces for the Observer pattern and command pattern stubs.

Design Pattern: Observer
  IObserver  — abstract observer (StatusDisplay will implement this)
  IObservable — abstract subject  (HeatingController will implement this)

Traceability: SD-NF-01 (2-second display update requirement)
"""

from abc import ABC, abstractmethod


# ──────────────────────────────────────────────
#  Observer Pattern Interfaces
# ──────────────────────────────────────────────

class IObserver(ABC):
    """
    Abstract Observer.

    Any class that needs to react to HeatingController state changes
    must implement this interface.
    """

    @abstractmethod
    def update(self, is_heating: bool, temperature: float,
                active_slot) -> None:
        """
        Called by the Subject when its state changes.

        Args:
            is_heating  : whether the thermostat is currently heating
            temperature : current temperature reading
            active_slot : the active ScheduleSlot or None
        """
        pass


class IObservable(ABC):
    """
    Abstract Subject (Observable).

    HeatingController inherits from this to implement the
    Observer pattern.
    """

    @abstractmethod
    def register_observer(self, observer: IObserver) -> None:
        pass

    @abstractmethod
    def remove_observer(self, observer: IObserver) -> None:
        pass

    @abstractmethod
    def notify_observers(self) -> None:
        pass
