"""
thermostat_simulator.py
-----------------------
Radio Thermostat Time Control — Iteration 1
Class: ThermostatSimulator

Simulates the physical thermostat radio hardware.
Required by assignment: "Interfaces to assumed hardware must be
simulated using software."

Traceability: all sub-functionalities that interact with hardware
"""


class ThermostatSimulator:
    """
    Software simulation of the physical thermostat hardware.

    In a real system this class would send radio commands to the
    actual thermostat device.  Here it maintains an internal state
    that mirrors what the hardware would do.

    Design note: kept deliberately simple — the assignment says
    "This can be implemented in a very simple way."
    """

    # Temperature limits (constants — avoids Magic Values anti-pattern)
    MIN_TEMP: float = 5.0    # Celsius — frost protection minimum
    MAX_TEMP: float = 30.0   # Celsius — reasonable maximum

    def __init__(self):
        self._is_heating: bool = False
        self._current_temperature: float = 18.0   # default room temp
        self._target_temperature: float = 18.0

    # ------------------------------------------------------------------
    # Hardware interface (simulated)
    # ------------------------------------------------------------------

    def set_temperature(self, temperature: float) -> None:
        """
        Command the thermostat to heat to the given temperature.
        Clamps value to [MIN_TEMP, MAX_TEMP].
        """
        clamped = max(self.MIN_TEMP, min(self.MAX_TEMP, temperature))
        self._target_temperature = clamped
        self._is_heating = True
        # Simulate: current temp moves toward target (simplified)
        self._current_temperature = clamped

    def turn_off(self) -> None:
        """Command the thermostat to stop heating."""
        self._is_heating = False

    # ------------------------------------------------------------------
    # Status queries
    # ------------------------------------------------------------------

    def is_heating(self) -> bool:
        """Return True if the thermostat is currently heating."""
        return self._is_heating

    def get_current_temperature(self) -> float:
        """Return the current (simulated) room temperature."""
        return self._current_temperature

    def get_target_temperature(self) -> float:
        """Return the target temperature last commanded."""
        return self._target_temperature

    def get_status(self) -> dict:
        """
        Return a status dictionary — used by StatusDisplay.

        Traceability: SD-F-01, SD-F-03
        """
        return {
            "is_heating": self._is_heating,
            "current_temperature": self._current_temperature,
            "target_temperature": self._target_temperature,
        }

    def __repr__(self) -> str:
        state = "HEATING" if self._is_heating else "IDLE"
        return (
            f"ThermostatSimulator({state}, "
            f"current={self._current_temperature}°C, "
            f"target={self._target_temperature}°C)"
        )
