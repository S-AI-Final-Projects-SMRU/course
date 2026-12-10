"""Unit tests for the R16-T004 security-scenario rubric, state trace, and invariant."""

from copy import deepcopy
from pathlib import Path
import subprocess
import sys
import unittest

LAB_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB_DIR))

from example import (  # noqa: E402
    evaluate_scenario,
    get_scenarios,
    verify_trace_invariant,
)


class TestSecurityScenarioRubric(unittest.TestCase):
    def test_complete_scenario_passes(self):
        scenario = get_scenarios()["complete_pass"]
        result = evaluate_scenario(scenario)
        self.assertEqual(result["status"], "pass")
        self.assertEqual(result["missing_fields"], [])
        self.assertEqual(result["overlap_terms"], ["model", "weights"])
        self.assertTrue(result["human_review_judges_explanation"])
        self.assertTrue(result["simulated_structural_rubric"])

    def test_missing_asset_scenario_fails(self):
        scenario = get_scenarios()["missing_asset_fail"]
        result = evaluate_scenario(scenario)
        self.assertEqual(result["status"], "fail")
        self.assertEqual(result["missing_fields"], ["asset"])
        self.assertEqual(result["overlap_terms"], [])

    def test_unrelated_control_flagged_for_review(self):
        scenario = get_scenarios()["unrelated_control_review"]
        result = evaluate_scenario(scenario)
        self.assertEqual(result["status"], "review")
        self.assertEqual(result["missing_fields"], [])
        self.assertEqual(result["overlap_terms"], [])

    def test_intermediate_trace_and_invariant_hold_for_all_scenarios(self):
        for scenario in get_scenarios().values():
            result = evaluate_scenario(scenario)
            self.assertEqual(len(result["trace"]), 3)
            self.assertTrue(verify_trace_invariant(result))

    def test_invariant_detects_corrupted_trace_or_final_status(self):
        result = evaluate_scenario(get_scenarios()["missing_asset_fail"])
        bad_status = deepcopy(result)
        bad_status["status"] = "pass"
        with self.assertRaises(AssertionError):
            verify_trace_invariant(bad_status)

        bad_trace = deepcopy(result)
        bad_trace["trace"][0]["complete"] = True
        with self.assertRaises(AssertionError):
            verify_trace_invariant(bad_trace)

    def test_cli_fresh_process_scenarios(self):
        all_proc = subprocess.run(
            [sys.executable, str(LAB_DIR / "example.py")],
            check=True,
            capture_output=True,
            text=True,
        )
        self.assertIn("complete_pass (simulated): status=pass", all_proc.stdout)
        self.assertIn("missing_asset_fail (simulated): status=fail", all_proc.stdout)
        self.assertIn("unrelated_control_review (simulated): status=review", all_proc.stdout)
        self.assertIn("invariant_ok=True", all_proc.stdout)

        for name, expected in (
            ("complete_pass", "status=pass"),
            ("missing_asset_fail", "status=fail"),
            ("unrelated_control_review", "status=review"),
        ):
            proc = subprocess.run(
                [sys.executable, str(LAB_DIR / "example.py"), "--scenario", name],
                check=True,
                capture_output=True,
                text=True,
            )
            self.assertIn(expected, proc.stdout)

        invalid_proc = subprocess.run(
            [sys.executable, str(LAB_DIR / "example.py"), "--scenario", "invalid_name"],
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(invalid_proc.returncode, 0)


if __name__ == "__main__":
    unittest.main()
