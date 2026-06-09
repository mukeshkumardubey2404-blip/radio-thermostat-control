"""
main.py
-------
Radio Thermostat Time Control — Entry Point
Iteration 1

Wires all components together and launches the tkinter GUI.

Run with:
    cd src
    python main.py
"""

import sys
import os
import tkinter as tk

# Ensure src/ is on the path when running from project root
sys.path.insert(0, os.path.dirname(__file__))

from thermostat_simulator import ThermostatSimulator
from heating_controller import HeatingController
from schedule_manager import ScheduleManager
from timer_service import TimerService
from status_display import StatusDisplay


def main() -> None:
    """
    Bootstrap the application.

    Wiring order (matches the layer architecture):
      1. Data/Simulation layer  — ThermostatSimulator
      2. Business Logic layer   — ScheduleManager (Singleton)
                                  HeatingController
                                  TimerService (started but tick() is stub)
      3. UI layer               — StatusDisplay (registers as Observer)
    """

    # ── Data / Simulation layer ───────────────────────────────────────
    thermostat = ThermostatSimulator()

    # ── Business logic layer ──────────────────────────────────────────
    # Singleton — loads persisted schedules from disk automatically
    manager = ScheduleManager.get_instance()

    controller = HeatingController(thermostat)

    timer = TimerService(controller, manager)
    timer.start()   # background thread running — tick() is stub in Iter 1

    # ── UI layer ──────────────────────────────────────────────────────
    root = tk.Tk()
    app = StatusDisplay(root, controller, manager)  # registers as Observer

    # Graceful shutdown on window close
    def on_close():
        timer.stop()
        root.destroy()

    root.protocol("WM_DELETE_WINDOW", on_close)

    # Initial display refresh
    app.show_status()

    root.mainloop()


if __name__ == "__main__":
    main()
