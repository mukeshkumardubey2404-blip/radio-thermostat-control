"""
schedule_manager.py
-------------------
Radio Thermostat Time Control — Iteration 1
Class: ScheduleManager

Manages all schedule slots — add, remove, enable, disable, validate.
Persists data via PersistenceLayer.

Design Pattern: Singleton
  Only one ScheduleManager instance should exist — prevents data
  inconsistency when multiple parts of the app access schedules.

Traceability: SE-F-01, SE-F-02, SE-F-03, SE-NF-01, DE-F-01, DE-F-02
"""

from datetime import time
from typing import List, Optional

from schedule_slot import ScheduleSlot
from persistence_layer import PersistenceLayer


class ScheduleManager:
    """
    Manages the collection of ScheduleSlot objects.

    Singleton pattern: use ScheduleManager.get_instance() to get
    the single shared instance — do NOT call ScheduleManager() directly
    after the first initialisation.
    """

    # ── Singleton implementation ──────────────────────────────────────
    _instance: Optional["ScheduleManager"] = None

    @classmethod
    def get_instance(cls) -> "ScheduleManager":
        """
        Return the single ScheduleManager instance.
        Creates it on first call.

        Design Pattern: Singleton
        """
        if cls._instance is None:
            cls._instance = cls.__new__(cls)
            cls._instance._initialise()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        """
        Reset the singleton — used in unit tests ONLY.
        Never call this in production code.
        """
        cls._instance = None

    def _initialise(self) -> None:
        """Internal init — called once by get_instance()."""
        self._persistence = PersistenceLayer()
        self._slots: List[ScheduleSlot] = []
        self._next_id: int = 1
        self.load()

    # ── Validation ────────────────────────────────────────────────────

    # Temperature limits (constants — avoids Magic Values anti-pattern)
    MIN_TEMP: float = 5.0
    MAX_TEMP: float = 30.0

    def validate_input(self, start_str: str, end_str: str,
                       temp_str: str) -> tuple[bool, str]:
        """
        Validate raw string inputs from the GUI form.

        Returns:
            (True, "")              if valid
            (False, error_message)  if invalid

        Traceability: SE-F-03
        """
        # Validate times
        try:
            start = time.fromisoformat(start_str.strip())
        except ValueError:
            return False, f"Invalid start time '{start_str}'. Use HH:MM format."

        try:
            end = time.fromisoformat(end_str.strip())
        except ValueError:
            return False, f"Invalid end time '{end_str}'. Use HH:MM format."

        if start >= end:
            return False, "Start time must be before end time."

        # Validate temperature
        try:
            temp = float(temp_str.strip())
        except ValueError:
            return False, f"Invalid temperature '{temp_str}'. Enter a number."

        if not (self.MIN_TEMP <= temp <= self.MAX_TEMP):
            return False, (
                f"Temperature must be between {self.MIN_TEMP}°C "
                f"and {self.MAX_TEMP}°C."
            )

        return True, ""

    # ── CRUD operations ───────────────────────────────────────────────

    def add_slot(self, start_str: str, end_str: str,
                 temp_str: str) -> tuple[bool, str]:
        """
        Validate inputs and add a new ScheduleSlot.

        Returns (True, "") on success or (False, error_msg) on failure.

        Traceability: SE-F-01, SE-F-02
        """
        valid, error = self.validate_input(start_str, end_str, temp_str)
        if not valid:
            return False, error

        start = time.fromisoformat(start_str.strip())
        end = time.fromisoformat(end_str.strip())
        temp = float(temp_str.strip())

        slot = ScheduleSlot(
            slot_id=self._next_id,
            start_time=start,
            end_time=end,
            temperature=temp,
        )
        self._slots.append(slot)
        self._next_id += 1
        self.save()
        return True, ""

    def remove_slot(self, slot_id: int) -> bool:
        """
        Remove the slot with the given id.
        Returns True if found and removed, False otherwise.
        """
        original_len = len(self._slots)
        self._slots = [s for s in self._slots if s.slot_id != slot_id]
        if len(self._slots) < original_len:
            self.save()
            return True
        return False

    def enable_slot(self, slot_id: int) -> bool:
        """
        Enable a disabled slot.
        Traceability: DE-F-02
        """
        slot = self._find_slot(slot_id)
        if slot:
            slot.enable()
            self.save()
            return True
        return False

    def disable_slot(self, slot_id: int) -> bool:
        """
        Disable a slot without deleting it.
        Traceability: DE-F-01
        """
        slot = self._find_slot(slot_id)
        if slot:
            slot.disable()
            self.save()
            return True
        return False

    def get_active_slot(self, current_time: time) -> Optional[ScheduleSlot]:
        """
        Return the first enabled slot whose time window covers
        current_time, or None if no slot is active.

        Used by HeatingController in Iteration 2.
        Traceability: AH-F-01
        """
        for slot in self._slots:
            if slot.is_active(current_time):
                return slot
        return None

    def get_all_slots(self) -> List[ScheduleSlot]:
        """Return a copy of all slots (enabled and disabled)."""
        return list(self._slots)

    # ── Persistence ───────────────────────────────────────────────────

    def save(self) -> None:
        """Persist current slots to disk.  Traceability: SE-F-02"""
        self._persistence.save_schedules(self._slots)

    def load(self) -> None:
        """
        Load slots from disk.
        Restores the next_id counter to avoid ID collisions.
        Traceability: SE-NF-01
        """
        self._slots = self._persistence.load_schedules()
        if self._slots:
            self._next_id = max(s.slot_id for s in self._slots) + 1
        else:
            self._next_id = 1

    # ── Internal helpers ──────────────────────────────────────────────

    def _find_slot(self, slot_id: int) -> Optional[ScheduleSlot]:
        for slot in self._slots:
            if slot.slot_id == slot_id:
                return slot
        return None
