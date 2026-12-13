"""Unit tests for the R16-T008 inclusive rectangular geofence and recovery stream."""

from pathlib import Path
import subprocess
import sys
import unittest

LAB_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB_DIR))

from example import (  # noqa: E402
    classify_geofence,
    get_scenarios,
    process_coordinate_stream,
)


class TestRectangularGeofence(unittest.TestCase):
    def test_inside_boundary_and_outside_coordinates(self):
        self.assertEqual(classify_geofence(15, 75), "inside")
        self.assertEqual(classify_geofence(10, 70), "inside")
        self.assertEqual(classify_geofence(20, 80), "inside")
        self.assertEqual(classify_geofence(21, 75), "outside")
        self.assertEqual(classify_geofence(15, 69.9), "outside")

    def test_invalid_and_missing_coordinates_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "Invalid latitude 100"):
            classify_geofence(100, 75)

        with self.assertRaisesRegex(ValueError, "Missing latitude"):
            classify_geofence(None, 75)

        with self.assertRaises(TypeError):
            classify_geofence("15", 75)

        with self.assertRaises(ValueError):
            classify_geofence(float("nan"), 75)

    def test_stream_isolates_invalid_records_and_recovers_on_next_valid_input(self):
        scenarios = get_scenarios()
        results = process_coordinate_stream(scenarios)
        statuses = [row["status"] for row in results]
        expected = [row["expected_status"] for row in scenarios]
        self.assertEqual(statuses, expected)

        invalid_row = results[3]
        self.assertEqual(invalid_row["record_id"], "invalid_latitude")
        self.assertEqual(invalid_row["status"], "rejected")
        self.assertIn("Invalid latitude 100", invalid_row["error"])

        recovery_row = results[5]
        self.assertEqual(recovery_row["record_id"], "recovery_valid")
        self.assertEqual(recovery_row["status"], "inside")
        self.assertTrue(recovery_row["recovered"])

    def test_cli_fresh_process_scenarios(self):
        proc = subprocess.run(
            [sys.executable, str(LAB_DIR / "example.py")],
            check=True,
            capture_output=True,
            text=True,
        )
        self.assertIn("normal_inside (simulated rectangular fixture): coords=(15, 75) -> status=inside", proc.stdout)
        self.assertIn("boundary_corner (simulated rectangular fixture): coords=(10, 70) -> status=inside", proc.stdout)
        self.assertIn("outside_north (simulated rectangular fixture): coords=(21, 75) -> status=outside", proc.stdout)
        self.assertIn("invalid_latitude (simulated rectangular fixture): coords=(100, 75) -> status=rejected", proc.stdout)
        self.assertIn("recovery_valid (simulated rectangular fixture): coords=(15, 75) -> status=inside, recovered_after_error=True", proc.stdout)

        invalid_flag = subprocess.run(
            [sys.executable, str(LAB_DIR / "example.py"), "--scenario", "unknown"],
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(invalid_flag.returncode, 0)


if __name__ == "__main__":
    unittest.main()
