"""Unit tests for the R16-T002 reproducible-error boundary fixture."""

from pathlib import Path
import subprocess
import sys
import unittest

LAB_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB_DIR))

from example import (  # noqa: E402
    MAX_SEQ_LENGTH,
    build_error_report,
    get_boundary_fixtures,
    simulate_forward_pass,
)


class TestReproducibleErrorFixture(unittest.TestCase):
    def test_smallest_valid_single_token_succeeds(self):
        fixtures = get_boundary_fixtures()
        result = simulate_forward_pass(fixtures["valid"])
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["token_count"], 1)
        self.assertEqual(result["max_length"], MAX_SEQ_LENGTH)
        self.assertTrue(result["simulated"])

    def test_boundary_max_length_succeeds(self):
        fixtures = get_boundary_fixtures()
        result = simulate_forward_pass(fixtures["boundary"])
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["token_count"], 512)
        self.assertEqual(result["max_length"], 512)

    def test_smallest_invalid_exceeds_boundary_and_raises_index_error(self):
        fixtures = get_boundary_fixtures()
        with self.assertRaises(IndexError) as ctx:
            simulate_forward_pass(fixtures["invalid"])
        self.assertIn("index out of range in self", str(ctx.exception))
        self.assertIn("513 exceeds max_length 512", str(ctx.exception))

    def test_removing_triggering_token_succeeds(self):
        fixtures = get_boundary_fixtures()
        trimmed = fixtures["invalid"][:-1]
        self.assertEqual(len(trimmed), 512)
        result = simulate_forward_pass(trimmed)
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["token_count"], 512)

    def test_rejects_empty_tokens_and_non_positive_max_length(self):
        with self.assertRaises(ValueError):
            simulate_forward_pass([])
        with self.assertRaises(ValueError):
            simulate_forward_pass(["tok"], max_length=0)

    def test_structured_report_contains_all_five_fields_without_secrets(self):
        fixtures = get_boundary_fixtures()
        report = build_error_report(fixtures["invalid"])
        required_fields = (
            "environment",
            "exact_command",
            "expected_result",
            "actual_result",
            "traceback",
        )
        for field in required_fields:
            self.assertIn(field, report)
            self.assertTrue(report[field].strip())

        self.assertFalse(report["succeeded"])
        self.assertIn("IndexError", report["actual_result"])
        self.assertIn("Traceback (most recent call last):", report["traceback"])
        self.assertIn("IndexError: index out of range in self", report["traceback"])

        serialized = "\n".join(str(report[field]) for field in required_fields)
        for secret_marker in ("HF_TOKEN", "API_KEY", "SECRET", "PASSWORD", "Bearer "):
            self.assertNotIn(secret_marker, serialized)

    def test_structured_report_succeeds_without_triggering_input(self):
        fixtures = get_boundary_fixtures()
        report = build_error_report(fixtures["boundary"])
        self.assertTrue(report["succeeded"])
        self.assertIn("Succeeded", report["actual_result"])
        self.assertEqual(report["traceback"], "None (no exception raised)")

    def test_cli_fresh_process_report_and_boundary_modes(self):
        report_proc = subprocess.run(
            [sys.executable, str(LAB_DIR / "example.py")],
            check=True,
            capture_output=True,
            text=True,
        )
        self.assertIn("valid (simulated): status=ok, token_count=1", report_proc.stdout)
        self.assertIn("boundary (simulated): status=ok, token_count=512", report_proc.stdout)
        for field in (
            "environment:",
            "exact_command:",
            "expected_result:",
            "actual_result:",
            "traceback:",
        ):
            self.assertIn(field, report_proc.stdout)

        invalid_proc = subprocess.run(
            [sys.executable, str(LAB_DIR / "example.py"), "--case", "invalid"],
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(invalid_proc.returncode, 0)
        self.assertIn("IndexError: index out of range in self", invalid_proc.stderr)

        boundary_proc = subprocess.run(
            [sys.executable, str(LAB_DIR / "example.py"), "--case", "boundary"],
            check=True,
            capture_output=True,
            text=True,
        )
        self.assertIn("boundary (simulated): status=ok, token_count=512", boundary_proc.stdout)


if __name__ == "__main__":
    unittest.main()
