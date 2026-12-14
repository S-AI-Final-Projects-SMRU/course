"""Unit tests for the R16-T010 token-budget preflight and applied scenario questions."""

from pathlib import Path
import subprocess
import sys
import unittest

LAB_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB_DIR))

from example import (  # noqa: E402
    TOKENIZER_LABEL,
    get_applied_questions,
    preflight_token_budget,
    verify_applied_questions,
)


class TestTokenBudgetPreflightAssessment(unittest.TestCase):
    def test_budget_three_truncates_four_word_prompt(self):
        res = preflight_token_budget("one two three four", 3)
        self.assertEqual(res["tokenizer"], TOKENIZER_LABEL)
        self.assertEqual(res["total_tokens"], 4)
        self.assertEqual(res["retained_tokens"], ["one", "two", "three"])
        self.assertEqual(res["removed_count"], 1)
        self.assertTrue(res["truncated"])

    def test_empty_input_and_exact_budget_retain_without_truncation(self):
        empty = preflight_token_budget("", 3)
        self.assertEqual(empty["retained_tokens"], [])
        self.assertEqual(empty["removed_count"], 0)
        self.assertFalse(empty["truncated"])

        exact = preflight_token_budget("one two", 2)
        self.assertEqual(exact["retained_tokens"], ["one", "two"])
        self.assertEqual(exact["removed_count"], 0)
        self.assertFalse(exact["truncated"])

    def test_negative_budget_and_invalid_types_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "non-negative"):
            preflight_token_budget("one two", -1)
        with self.assertRaises(TypeError):
            preflight_token_budget("one two", True)
        with self.assertRaises(TypeError):
            preflight_token_budget(123, 3)

    def test_three_applied_questions_have_rationales_and_executable_checks(self):
        questions = get_applied_questions()
        self.assertEqual(
            [q["category"] for q in questions],
            ["predict an output", "diagnose a failure", "choose a boundary policy"],
        )
        for q in questions:
            self.assertTrue(q["rationale"].strip())

        outcomes = verify_applied_questions()
        self.assertEqual(len(outcomes), 3)

    def test_cli_fresh_process_scenarios_and_questions(self):
        proc = subprocess.run(
            [sys.executable, str(LAB_DIR / "example.py")],
            check=True,
            capture_output=True,
            text=True,
        )
        self.assertIn(
            f"over_budget ({TOKENIZER_LABEL}): retained=['one', 'two', 'three'], removed_count=1, truncated=True",
            proc.stdout,
        )
        self.assertIn(
            f"empty_input ({TOKENIZER_LABEL}): retained=[], removed_count=0, truncated=False",
            proc.stdout,
        )
        self.assertIn(
            f"negative_budget ({TOKENIZER_LABEL}): rejected (budget must be non-negative, got -1.)",
            proc.stdout,
        )
        self.assertIn("question predict_output [predict an output]: verified=True", proc.stdout)
        self.assertIn("question diagnose_failure [diagnose a failure]: verified=True", proc.stdout)
        self.assertIn("question boundary_policy [choose a boundary policy]: verified=True", proc.stdout)

        invalid = subprocess.run(
            [sys.executable, str(LAB_DIR / "example.py"), "--scenario", "invalid"],
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(invalid.returncode, 0)


if __name__ == "__main__":
    unittest.main()
