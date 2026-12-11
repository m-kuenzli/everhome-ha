"""Tests for the pure helpers. Run with: python3 -m unittest discover tests"""

import importlib.util
import pathlib
import unittest

# Load logic.py directly so the tests need no Home Assistant install.
_path = pathlib.Path(__file__).parents[1] / "custom_components" / "everhome" / "logic.py"
_spec = importlib.util.spec_from_file_location("everhome_logic", _path)
logic = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(logic)

# Invented example devices (not a real home).
SHUTTER = {
    "id": 101,
    "name": "Rollo Beispielzimmer",
    "subtype": "shutter",
    "actions": [{"key": "up", "type": "button"}, {"key": "stop", "type": "button"}, {"key": "down", "type": "button"}],
    "states": {"general": "down"},
}
AWNING = {
    "id": 102,
    "name": "Markise Test",
    "subtype": "awning",
    "actions": [{"key": "in"}, {"key": "out"}, {"key": "stop"}],
    "states": {"general": "out"},
}
LAMP = {"id": 103, "name": "Lampe", "subtype": "light", "actions": [{"key": "on"}, {"key": "off"}]}


class LogicTest(unittest.TestCase):
    def test_is_cover(self):
        self.assertTrue(logic.is_cover(SHUTTER))
        self.assertTrue(logic.is_cover(AWNING))
        self.assertFalse(logic.is_cover(LAMP))
        self.assertFalse(logic.is_cover({**SHUTTER, "disabled": True}))

    def test_shutter_actions(self):
        self.assertEqual(logic.cover_actions(SHUTTER), {"open": "up", "close": "down", "stop": "stop"})

    def test_awning_out_means_open(self):
        self.assertEqual(logic.cover_actions(AWNING), {"open": "out", "close": "in", "stop": "stop"})
        self.assertFalse(logic.is_closed(AWNING))
        self.assertTrue(logic.is_closed({**AWNING, "states": {"general": "in"}}))

    def test_keys_keep_their_case(self):
        device = {**SHUTTER, "actions": [{"key": "UP"}, {"key": "Down"}]}
        self.assertEqual(logic.cover_actions(device), {"open": "UP", "close": "Down", "stop": None})

    def test_closed_state(self):
        self.assertTrue(logic.is_closed(SHUTTER))
        self.assertFalse(logic.is_closed({**SHUTTER, "states": {"general": "up"}}))
        self.assertFalse(logic.is_closed({**SHUTTER, "states": {"state": {"value": "open"}}}))
        self.assertIsNone(logic.is_closed({**SHUTTER, "states": {}}))
        self.assertIsNone(logic.is_closed({**SHUTTER, "states": []}))

    def test_position(self):
        self.assertIsNone(logic.position(SHUTTER))
        self.assertEqual(logic.position({**SHUTTER, "states": {"position": "42.4"}}), 42)
        self.assertEqual(logic.position({**SHUTTER, "states": {"level": {"value": 140}}}), 100)

    def test_devices_from(self):
        self.assertEqual(len(logic.devices_from([SHUTTER, LAMP, {"name": "no id"}])), 2)
        self.assertEqual(len(logic.devices_from({"devices": [SHUTTER]})), 1)
        self.assertEqual(len(logic.devices_from({"101": SHUTTER, "103": LAMP})), 2)
        self.assertEqual(logic.devices_from("oops"), [])


if __name__ == "__main__":
    unittest.main()
