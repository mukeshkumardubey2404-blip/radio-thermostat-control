"""
persistence_layer.py
--------------------
Radio Thermostat Time Control — Iteration 1
Class: PersistenceLayer

Saves and loads schedule slots to/from a JSON file.
Traceability: SE-F-02, SE-NF-01
"""

import json
import os
from typing import List

from schedule_slot import ScheduleSlot

# Default path — stored in the data/ folder next to src/
DEFAULT_FILE_PATH = os.path.join(
    os.path.dirname(__file__), "..", "data", "schedules.json"
)


class PersistenceLayer:
    """
    Handles reading and writing schedule data to disk.

    All data is stored as JSON so it is human-readable and
    survives application restarts (SE-NF-01).
    """

    def __init__(self, file_path: str = DEFAULT_FILE_PATH):
        self.file_path = os.path.abspath(file_path)
        # Ensure the data directory exists
        os.makedirs(os.path.dirname(self.file_path), exist_ok=True)

    # ------------------------------------------------------------------
    # Public interface
    # ------------------------------------------------------------------

    def save_schedules(self, slots: List[ScheduleSlot]) -> None:
        """
        Persist the list of schedule slots to JSON file.
        Overwrites any existing file content.

        Traceability: SE-F-02
        """
        data = [slot.to_dict() for slot in slots]
        with open(self.file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    def load_schedules(self) -> List[ScheduleSlot]:
        """
        Load schedule slots from the JSON file.
        Returns an empty list if the file does not exist yet.

        Traceability: SE-NF-01
        """
        if not os.path.exists(self.file_path):
            return []
        try:
            with open(self.file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            return [ScheduleSlot.from_dict(item) for item in data]
        except (json.JSONDecodeError, KeyError, ValueError):
            # Corrupted file — return empty list, do not crash
            return []
