
from datetime import time


class ScheduleSlot:

    def __init__(self, slot_id: int, start_time: time,
                 end_time: time, temperature: float, enabled: bool = True):
        self.slot_id = slot_id
        self.start_time = start_time
        self.end_time = end_time
        self.temperature = temperature
        self.enabled = enabled

    def is_active(self, current_time: time) -> bool:

        if not self.enabled:
            return False
        return self.start_time <= current_time < self.end_time

    def enable(self) -> None:
        self.enabled = True

    def disable(self) -> None:
        self.enabled = False

    def to_dict(self) -> dict:
        """Convert to JSON-serialisable dict."""
        return {
            "slot_id": self.slot_id,
            "start_time": self.start_time.strftime("%H:%M"),
            "end_time": self.end_time.strftime("%H:%M"),
            "temperature": self.temperature,
            "enabled": self.enabled,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "ScheduleSlot":
        
        start = time.fromisoformat(data["start_time"])
        end = time.fromisoformat(data["end_time"])
        return cls(
            slot_id=data["slot_id"],
            start_time=start,
            end_time=end,
            temperature=float(data["temperature"]),
            enabled=bool(data["enabled"]),
        )

    # ------------------------------------------------------------------
    # Dunder helpers
    # ------------------------------------------------------------------

    def __repr__(self) -> str:
        state = "ON" if self.enabled else "OFF"
        return (
            f"ScheduleSlot(id={self.slot_id}, "
            f"{self.start_time.strftime('%H:%M')}-"
            f"{self.end_time.strftime('%H:%M')}, "
            f"{self.temperature}°C, {state})"
        )
