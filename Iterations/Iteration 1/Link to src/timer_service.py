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

from heating_controller import HeatingController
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

        Iteration 1: stub — does nothing yet.
        Iteration 2: call self._controller.check_and_trigger(current_time)
                     after wiring ScheduleManager into HeatingController.

        Traceability: AH-F-01, AH-NF-01
        """
        # TODO (Iteration 2): implement automatic trigger
        # current_time = datetime.now().time()
        # active_slot = self._manager.get_active_slot(current_time)
        # ... trigger or stop heating based on active_slot vs state
        pass

    def _run_loop(self) -> None:
        """Internal loop running on the background thread."""
        import time
        while self._running:
            self.tick()
            time.sleep(POLL_INTERVAL_SECONDS)
