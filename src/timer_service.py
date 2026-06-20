"""
timer_service.py
----------------
Radio Thermostat Time Control — Iteration 1 (stub) / Iteration 2 (full)
Class: TimerService

Polls the OS clock every second and calls HeatingController.
Fully implemented in Iteration 2.

Traceability: AH-F-01, AH-F-02, AH-NF-01
"""

import threading
from datetime import datetime

from heating_controller import HeatingController, HeatingState
from schedule_manager import ScheduleManager

# Poll interval in seconds — constant avoids Magic Values anti-pattern
POLL_INTERVAL_SECONDS: int = 1


class TimerService:
    """
    Background timer that drives automatic heating control.

    Iteration 1: class skeleton with start/stop wired up.
                 tick() is a stub.
    Iteration 2: tick() wired to HeatingController.check_and_trigger().
    """

    def __init__(self, controller: HeatingController,
                 manager: ScheduleManager):
        self._controller = controller
        self._manager = manager
        self._running = False
        self._thread: threading.Thread = None

    def start(self) -> None:
        """Start the background timer thread."""
        if self._running:
            return
        self._running = True
        self._thread = threading.Thread(
            target=self._run_loop, daemon=True, name="TimerServiceThread"
        )
        self._thread.start()

    def stop(self) -> None:
        """Stop the background timer thread."""
        self._running = False

    def tick(self) -> None:
        """
        Called every POLL_INTERVAL_SECONDS.
        Checks current time against active schedule slots.
        Starts or stops heating automatically.
   
        Traceability: AH-F-01, AH-F-02, AH-F-03, AH-NF-01
        """
        current_time = datetime.now().time()
        active_slot = self._manager.get_active_slot(current_time)

        if self._controller.get_state() == HeatingState.MANUAL:
            if active_slot:
                self._controller.start_heating(active_slot)
        elif active_slot and not self._controller.is_heating():
            self._controller.start_heating(active_slot)
        elif not active_slot and self._controller.is_heating():
            self._controller.stop_heating()

    def _run_loop(self) -> None:
        """Internal loop running on the background thread."""
        import time
        while self._running:
            self.tick()
            time.sleep(POLL_INTERVAL_SECONDS)
