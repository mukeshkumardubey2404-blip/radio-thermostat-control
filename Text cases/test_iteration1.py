"""
test_iteration1.py
------------------
Radio Thermostat Time Control — Unit Tests
Iteration 1

Test cases covering:
  TC-SE-01  Schedule Entry: add valid slot
  TC-SE-02  Schedule Entry: slot saved to persistence
  TC-SE-03  Schedule Entry: invalid input rejected with error message
  TC-SE-04  Persistence: data survives app restart (load after save)
  TC-SD-01  Status Display: heating on/off state via Observer
  TC-SD-02  Status Display: active slot shown via Observer
  TC-SD-03  Status Display: temperature shown via Observer
  TC-SD-04  Status Display: update called within 2 seconds of state change

Run with:
    cd src
    python -m pytest ../tests/test_iteration1.py -v
  or:
    python -m unittest ../tests/test_iteration1.py
"""

import sys
import os
import time
import unittest
import tempfile
from datetime import time as dtime

# Ensure src/ is importable
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from schedule_slot import ScheduleSlot
from persistence_layer import PersistenceLayer
from schedule_manager import ScheduleManager
from thermostat_simulator import ThermostatSimulator
from heating_controller import HeatingController, HeatingState
from interfaces import IObserver
from datetime import datetime, timedelta
from timer_service import TimerService

# ─────────────────────────────────────────────
#  Helper: mock observer to capture notifications
# ─────────────────────────────────────────────

class MockObserver(IObserver):
    """Captures update() calls for assertion in tests."""

    def __init__(self):
        self.called = False
        self.last_is_heating = None
        self.last_temperature = None
        self.last_active_slot = None
        self.call_count = 0

    def update(self, is_heating: bool, temperature: float, active_slot) -> None:
        self.called = True
        self.last_is_heating = is_heating
        self.last_temperature = temperature
        self.last_active_slot = active_slot
        self.call_count += 1


# ─────────────────────────────────────────────
#  TC-SE: Schedule Entry Tests
# ─────────────────────────────────────────────

class TestScheduleEntry(unittest.TestCase):
    """
    Tests for the Schedule Entry sub-functionality.
    Traceability: SE-F-01, SE-F-02, SE-F-03, SE-NF-01
    """

    def setUp(self):
        """Reset Singleton before each test and use a temp file."""
        ScheduleManager.reset_instance()
        self._temp_dir = tempfile.mkdtemp()
        self._temp_file = os.path.join(self._temp_dir, "test_schedules.json")
        # Patch the PersistenceLayer to use temp file
        self._manager = ScheduleManager.get_instance()
        self._manager._persistence = PersistenceLayer(self._temp_file)
        self._manager._slots = []
        self._manager._next_id = 1

    def tearDown(self):
        ScheduleManager.reset_instance()

    # TC-SE-01 — Add valid slot
    def test_add_valid_slot(self):
        """TC-SE-01: System allows user to add a valid schedule slot."""
        success, error = self._manager.add_slot("07:00", "08:30", "21.0")
        self.assertTrue(success, f"Expected success but got error: {error}")
        self.assertEqual(len(self._manager.get_all_slots()), 1)
        slot = self._manager.get_all_slots()[0]
        self.assertEqual(slot.start_time, dtime(7, 0))
        self.assertEqual(slot.end_time, dtime(8, 30))
        self.assertAlmostEqual(slot.temperature, 21.0)
        self.assertTrue(slot.enabled)

    # TC-SE-02 — Slot saved to persistence
    def test_slot_saved_to_file(self):
        """TC-SE-02: Saved slot is written to the JSON file."""
        self._manager.add_slot("09:00", "10:00", "20.0")
        self.assertTrue(
            os.path.exists(self._temp_file),
            "JSON file was not created after add_slot()"
        )

    # TC-SE-03a — Invalid time format
    def test_invalid_time_format_rejected(self):
        """TC-SE-03: Invalid time format produces an error message."""
        success, error = self._manager.add_slot("25:00", "26:00", "20.0")
        self.assertFalse(success)
        self.assertIn("time", error.lower())

    # TC-SE-03b — Start time after end time
    def test_start_after_end_rejected(self):
        """TC-SE-03: Start time >= end time is rejected."""
        success, error = self._manager.add_slot("10:00", "09:00", "20.0")
        self.assertFalse(success)
        self.assertIn("before", error.lower())

    # TC-SE-03c — Temperature out of range
    def test_temperature_out_of_range_rejected(self):
        """TC-SE-03: Temperature outside [5, 30] is rejected."""
        success, error = self._manager.add_slot("07:00", "08:00", "50.0")
        self.assertFalse(success)
        self.assertIn("temperature", error.lower())

    # TC-SE-03d — Non-numeric temperature
    def test_non_numeric_temperature_rejected(self):
        """TC-SE-03: Non-numeric temperature is rejected."""
        success, error = self._manager.add_slot("07:00", "08:00", "abc")
        self.assertFalse(success)
        self.assertIn("temperature", error.lower())

    # TC-SE-04 — Data survives restart
    def test_data_survives_restart(self):
        """TC-SE-04: Schedule data is retained after app restart (load after save)."""
        self._manager.add_slot("06:00", "07:00", "22.5")
        self._manager.add_slot("17:00", "19:00", "21.0")

        # Simulate restart: reset singleton and reload from same file
        ScheduleManager.reset_instance()
        new_manager = ScheduleManager.get_instance()
        new_manager._persistence = PersistenceLayer(self._temp_file)
        new_manager.load()

        slots = new_manager.get_all_slots()
        self.assertEqual(len(slots), 2)
        self.assertEqual(slots[0].start_time, dtime(6, 0))
        self.assertAlmostEqual(slots[1].temperature, 21.0)


# ─────────────────────────────────────────────
#  TC-SD: Status Display Tests (via Observer)
# ─────────────────────────────────────────────

class TestStatusDisplay(unittest.TestCase):
    """
    Tests for the Current Status Display sub-functionality.
    Uses MockObserver — does not require tkinter to be running.
    Traceability: SD-F-01, SD-F-02, SD-F-03, SD-NF-01
    """

    def setUp(self):
        self._thermostat = ThermostatSimulator()
        self._controller = HeatingController(self._thermostat)
        self._observer = MockObserver()
        self._controller.register_observer(self._observer)

        # Build a test slot
        self._slot = ScheduleSlot(
            slot_id=1,
            start_time=dtime(8, 0),
            end_time=dtime(9, 0),
            temperature=21.0,
        )

    # TC-SD-01 — Heating state shown correctly
    def test_heating_state_on_notified(self):
        """TC-SD-01: Observer notified with is_heating=True after start_heating."""
        self._controller.start_heating(self._slot)
        self.assertTrue(self._observer.called)
        self.assertTrue(self._observer.last_is_heating)

    def test_heating_state_off_notified(self):
        """TC-SD-01: Observer notified with is_heating=False after stop_heating."""
        self._controller.start_heating(self._slot)
        self._controller.stop_heating()
        self.assertFalse(self._observer.last_is_heating)

    # TC-SD-02 — Active slot shown
    def test_active_slot_notified(self):
        """TC-SD-02: Observer receives the active slot when heating starts."""
        self._controller.start_heating(self._slot)
        self.assertEqual(self._observer.last_active_slot, self._slot)

    def test_no_active_slot_when_idle(self):
        """TC-SD-02: Observer receives None for active slot when idle."""
        self._controller.start_heating(self._slot)
        self._controller.stop_heating()
        self.assertIsNone(self._observer.last_active_slot)

    # TC-SD-03 — Temperature shown
    def test_temperature_notified_on_heating(self):
        """TC-SD-03: Observer receives correct temperature when heating starts."""
        self._controller.start_heating(self._slot)
        self.assertAlmostEqual(
            self._observer.last_temperature, 21.0, places=1
        )

    # TC-SD-04 — Observer called immediately (synchronous = within 2s)
    def test_observer_called_synchronously(self):
        """
        TC-SD-04: Observer is notified synchronously — satisfies the
        2-second update NFR (SD-NF-01) because notification is immediate.
        """
        start = time.monotonic()
        self._controller.start_heating(self._slot)
        elapsed = time.monotonic() - start
        self.assertTrue(
            self._observer.called,
            "Observer was never called"
        )
        self.assertLess(
            elapsed, 2.0,
            f"Observer notified after {elapsed:.3f}s — exceeds 2s NFR"
        )


# ─────────────────────────────────────────────
#  TC-SIM: ThermostatSimulator Tests
# ─────────────────────────────────────────────

class TestThermostatSimulator(unittest.TestCase):
    """Basic tests for the hardware simulator."""

    def setUp(self):
        self._sim = ThermostatSimulator()

    def test_initial_state_is_not_heating(self):
        self.assertFalse(self._sim.is_heating())

    def test_set_temperature_activates_heating(self):
        self._sim.set_temperature(21.0)
        self.assertTrue(self._sim.is_heating())
        self.assertAlmostEqual(self._sim.get_current_temperature(), 21.0)

    def test_turn_off_stops_heating(self):
        self._sim.set_temperature(21.0)
        self._sim.turn_off()
        self.assertFalse(self._sim.is_heating())

    def test_temperature_clamped_to_max(self):
        self._sim.set_temperature(99.0)
        self.assertAlmostEqual(
            self._sim.get_target_temperature(),
            ThermostatSimulator.MAX_TEMP
        )

    def test_temperature_clamped_to_min(self):
        self._sim.set_temperature(0.0)
        self.assertAlmostEqual(
            self._sim.get_target_temperature(),
            ThermostatSimulator.MIN_TEMP
        )


# ─────────────────────────────────────────────
#  TC-SLOT: ScheduleSlot Tests
# ─────────────────────────────────────────────

class TestScheduleSlot(unittest.TestCase):
    """Unit tests for ScheduleSlot logic."""

    def setUp(self):
        self._slot = ScheduleSlot(
            slot_id=1,
            start_time=dtime(8, 0),
            end_time=dtime(9, 0),
            temperature=21.0,
        )

    def test_is_active_within_window(self):
        self.assertTrue(self._slot.is_active(dtime(8, 30)))

    def test_is_active_at_start(self):
        self.assertTrue(self._slot.is_active(dtime(8, 0)))

    def test_not_active_at_end(self):
        self.assertFalse(self._slot.is_active(dtime(9, 0)))

    def test_not_active_before_window(self):
        self.assertFalse(self._slot.is_active(dtime(7, 59)))

    def test_not_active_when_disabled(self):
        self._slot.disable()
        self.assertFalse(self._slot.is_active(dtime(8, 30)))

    def test_enable_reactivates_slot(self):
        self._slot.disable()
        self._slot.enable()
        self.assertTrue(self._slot.is_active(dtime(8, 30)))

    def test_serialisation_roundtrip(self):
        d = self._slot.to_dict()
        restored = ScheduleSlot.from_dict(d)
        self.assertEqual(restored.slot_id, self._slot.slot_id)
        self.assertEqual(restored.start_time, self._slot.start_time)
        self.assertEqual(restored.end_time, self._slot.end_time)
        self.assertAlmostEqual(restored.temperature, self._slot.temperature)
        self.assertEqual(restored.enabled, self._slot.enabled)

# ─────────────────────────────────────────────
#  Iteration 2 Test Cases
# ─────────────────────────────────────────────


# ─────────────────────────────────────────────
#  TC-AH: Automatic Heating Tests
# ─────────────────────────────────────────────

class TestAutomaticHeating(unittest.TestCase):

    def setUp(self):
        self._thermostat = ThermostatSimulator()
        self._controller = HeatingController(self._thermostat)
        ScheduleManager.reset_instance()
        self._manager = ScheduleManager.get_instance()
        self._manager._persistence = PersistenceLayer(tempfile.mktemp())
        self._manager._slots = []
        self._timer = TimerService(self._controller, self._manager)

    def test_heating_starts_when_slot_is_active(self):
        now = datetime.now()
        start = (now - timedelta(hours=1)).time()
        end = (now + timedelta(hours=1)).time()
        slot = ScheduleSlot(1, start, end, 21.0)
        self._manager._slots = [slot]
        self._timer.tick()
        self.assertTrue(self._controller.is_heating())

    def test_heating_stops_when_slot_ends(self):
        now = datetime.now()
        start = (now - timedelta(hours=2)).time()
        end = (now - timedelta(hours=1)).time()
        slot = ScheduleSlot(1, start, end, 21.0)
        self._manager._slots = [slot]
        self._controller.start_heating(slot)
        self._timer.tick()
        self.assertFalse(self._controller.is_heating())

    def test_remains_idle_when_no_active_slot(self):
        now = datetime.now()
        start = (now + timedelta(hours=1)).time()
        end = (now + timedelta(hours=2)).time()
        slot = ScheduleSlot(1, start, end, 21.0)
        self._manager._slots = [slot]
        self._timer.tick()
        self.assertFalse(self._controller.is_heating())

    def test_heating_starts_within_2_seconds(self):
        now = datetime.now()
        start = (now - timedelta(hours=1)).time()
        end = (now + timedelta(hours=1)).time()
        slot = ScheduleSlot(1, start, end, 21.0)
        self._manager._slots = [slot]
        import time
        t_start = time.monotonic()
        self._timer.tick()
        elapsed = time.monotonic() - t_start
        self.assertTrue(self._controller.is_heating())
        self.assertLess(elapsed, 2.0)

    def test_disabled_slot_does_not_trigger_heating(self):
        now = datetime.now()
        start = (now - timedelta(hours=1)).time()
        end = (now + timedelta(hours=1)).time()
        slot = ScheduleSlot(1, start, end, 21.0, enabled=False)
        self._manager._slots = [slot]
        self._timer.tick()
        self.assertFalse(self._controller.is_heating())


# =============================================================================
#  ITERATION 3 TEST CASES
# =============================================================================

# ─────────────────────────────────────────────
#  TC-MT: Manual Trigger Tests
# ─────────────────────────────────────────────

class TestManualTrigger(unittest.TestCase):

    def setUp(self):
        self._thermostat = ThermostatSimulator()
        self._controller = HeatingController(self._thermostat)

    def test_manual_trigger_starts_heating(self):
        """TC-MT-01: Manual trigger sets state to MANUAL and starts heating."""
        self._controller.manual_trigger(22.0)
        self.assertEqual(self._controller.get_state(), HeatingState.MANUAL)
        self.assertTrue(self._thermostat.is_heating())

    def test_manual_trigger_sets_correct_temperature(self):
        """TC-MT-01: Manual trigger commands the correct temperature."""
        self._controller.manual_trigger(23.5)
        self.assertAlmostEqual(self._thermostat.get_target_temperature(), 23.5)

    def test_cancel_manual_returns_to_idle(self):
        """TC-MT-02: Cancel manual returns state to IDLE and stops heating."""
        self._controller.manual_trigger(22.0)
        self._controller.cancel_manual()
        self.assertEqual(self._controller.get_state(), HeatingState.IDLE)
        self.assertFalse(self._thermostat.is_heating())

    def test_manual_trigger_notifies_observer(self):
        """TC-MT-03: Observer notified with MANUAL state on manual trigger."""
        observer = MockObserver()
        self._controller.register_observer(observer)
        self._controller.manual_trigger(22.0)
        self.assertTrue(observer.called)
        self.assertTrue(observer.last_is_heating)

    def test_manual_trigger_clears_active_slot(self):
        """TC-MT-01: Manual trigger clears any previously active slot."""
        slot = ScheduleSlot(1, dtime(8, 0), dtime(9, 0), 21.0)
        self._controller.start_heating(slot)
        self._controller.manual_trigger(22.0)
        self.assertIsNone(self._controller.get_active_slot())


# ─────────────────────────────────────────────
#  TC-DE: Schedule Disable/Enable Tests
# ─────────────────────────────────────────────

class TestScheduleDisableEnable(unittest.TestCase):

    def setUp(self):
        ScheduleManager.reset_instance()
        self._manager = ScheduleManager.get_instance()
        self._manager._persistence = PersistenceLayer(tempfile.mktemp())
        self._manager._slots = []
        self._manager.add_slot("08:00", "09:00", "21.0")

    def tearDown(self):
        ScheduleManager.reset_instance()

    def test_disable_slot_sets_enabled_false(self):
        """TC-DE-01: Disabling a slot sets its enabled flag to False."""
        slot_id = self._manager.get_all_slots()[0].slot_id
        result = self._manager.disable_slot(slot_id)
        self.assertTrue(result)
        self.assertFalse(self._manager.get_all_slots()[0].enabled)

    def test_enable_slot_sets_enabled_true(self):
        """TC-DE-02: Enabling a previously disabled slot sets enabled to True."""
        slot_id = self._manager.get_all_slots()[0].slot_id
        self._manager.disable_slot(slot_id)
        result = self._manager.enable_slot(slot_id)
        self.assertTrue(result)
        self.assertTrue(self._manager.get_all_slots()[0].enabled)

    def test_disabled_slot_not_returned_as_active(self):
        """TC-DE-03: A disabled slot is never returned by get_active_slot()."""
        slot_id = self._manager.get_all_slots()[0].slot_id
        self._manager.disable_slot(slot_id)
        active = self._manager.get_active_slot(dtime(8, 30))
        self.assertIsNone(active)

    def test_disable_persists_to_file(self):
        """TC-DE-04: Disabling a slot saves the change to disk."""
        slot_id = self._manager.get_all_slots()[0].slot_id
        self._manager.disable_slot(slot_id)

        ScheduleManager.reset_instance()
        reloaded = ScheduleManager.get_instance()
        reloaded._persistence = self._manager._persistence
        reloaded.load()

        self.assertFalse(reloaded.get_all_slots()[0].enabled)


if __name__ == "__main__":
    unittest.main(verbosity=2)
