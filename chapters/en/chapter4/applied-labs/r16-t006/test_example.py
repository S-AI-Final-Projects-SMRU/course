"""Unit tests for the R16-T006 decision table checker and refactored evaluator."""

from copy import deepcopy
from pathlib import Path
import subprocess
import sys
import unittest

LAB_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB_DIR))

from example import (  # noqa: E402
    check_decision_table,
    decide_pretrained_baseline,
    decide_pretrained_refactored,
    find_missing_facts,
    get_scenarios,
    verify_baseline_refactored_equivalence,
)


class TestPretrainedDecisionTable(unittest.TestCase):
    def test_published_scenarios_match_expected_decisions(self):
        results = check_decision_table(get_scenarios())
        decisions = {row["scenario_id"]: row["decision"] for row in results}
        self.assertEqual(
            decisions,
            {
                "normal": "use_auto_class",
                "boundary": "reject_task_mismatch",
                "missing_info": "review_missing_info",
            },
        )

    def test_extracted_find_missing_facts_and_before_after_equivalence(self):
        scenarios = get_scenarios()
        self.assertTrue(verify_baseline_refactored_equivalence(scenarios))

        missing_facts = scenarios[2]["facts"]
        self.assertEqual(
            find_missing_facts(missing_facts),
            ["checkpoint_task", "has_model_card_limits"],
        )

        arch_facts = {**scenarios[0]["facts"], "prefer_auto_class": False}
        self.assertEqual(
            decide_pretrained_baseline(arch_facts),
            decide_pretrained_refactored(arch_facts),
        )
        self.assertEqual(decide_pretrained_refactored(arch_facts)["decision"], "use_arch_class")

    def test_checker_fails_when_decision_is_deliberately_changed(self):
        mutated = [dict(s) for s in deepcopy(get_scenarios())]
        mutated[1]["expected_decision"] = "use_auto_class"
        with self.assertRaises(AssertionError):
            check_decision_table(mutated)

        with self.assertRaises(AssertionError):
            check_decision_table(
                get_scenarios(),
                evaluator=lambda _facts: {"decision": "wrong_decision", "missing_facts": []},
            )

    def test_cli_fresh_process_scenarios(self):
        proc = subprocess.run(
            [sys.executable, str(LAB_DIR / "example.py")],
            check=True,
            capture_output=True,
            text=True,
        )
        self.assertIn("normal (simulated local fixture): decision=use_auto_class", proc.stdout)
        self.assertIn(
            "boundary (simulated local fixture): decision=reject_task_mismatch", proc.stdout
        )
        self.assertIn(
            "missing_info (simulated local fixture): decision=review_missing_info", proc.stdout
        )
        self.assertIn("equivalent=True", proc.stdout)

        invalid = subprocess.run(
            [sys.executable, str(LAB_DIR / "example.py"), "--scenario", "invalid"],
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(invalid.returncode, 0)


if __name__ == "__main__":
    unittest.main()
