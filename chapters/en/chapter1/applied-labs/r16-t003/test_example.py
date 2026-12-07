"""Unit tests for the R16-T003 token-budget preflight comparison fixture."""

from pathlib import Path
import subprocess
import sys
import unittest

LAB_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB_DIR))

from example import (  # noqa: E402
    EXPECTED_FIXTURES,
    TOKENIZER_LABEL,
    compare_approaches,
    independent_budget_check,
    preflight_token_budget,
)


class TestTokenBudgetPreflight(unittest.TestCase):
    def test_over_budget_retains_three_and_reports_one_removed(self):
        result = preflight_token_budget("one two three four", 3)
        self.assertEqual(result["retained_tokens"], ["one", "two", "three"])
        self.assertEqual(result["retained_count"], 3)
        self.assertEqual(result["removed_count"], 1)
        self.assertTrue(result["truncated"])

    def test_empty_and_whitespace_input_retains_none(self):
        for empty_prompt in ("", "   "):
            result = preflight_token_budget(empty_prompt, 3)
            self.assertEqual(result["retained_tokens"], [])
            self.assertEqual(result["retained_count"], 0)
            self.assertEqual(result["removed_count"], 0)
            self.assertFalse(result["truncated"])

    def test_negative_budget_is_rejected(self):
        with self.assertRaises(ValueError):
            preflight_token_budget("one two", -1)
        with self.assertRaises(ValueError):
            independent_budget_check("one two", -1)

    def test_exact_and_zero_budget_boundaries(self):
        exact = preflight_token_budget("one two three", 3)
        self.assertEqual(exact["retained_tokens"], ["one", "two", "three"])
        self.assertEqual(exact["removed_count"], 0)
        self.assertFalse(exact["truncated"])

        zero = preflight_token_budget("one two", 0)
        self.assertEqual(zero["retained_tokens"], [])
        self.assertEqual(zero["removed_count"], 2)
        self.assertTrue(zero["truncated"])

    def test_two_approaches_and_expected_table_agree_on_identical_inputs(self):
        for row in EXPECTED_FIXTURES:
            direct = preflight_token_budget(row["prompt"], row["budget"])
            simple = independent_budget_check(row["prompt"], row["budget"])
            comp = compare_approaches(row["prompt"], row["budget"])

            self.assertTrue(comp["matches"])
            self.assertEqual(direct["retained_tokens"], row["retained_tokens"])
            self.assertEqual(direct["removed_count"], row["removed_count"])
            self.assertEqual(direct["truncated"], row["truncated"])
            self.assertEqual(simple["retained_tokens"], row["retained_tokens"])
            self.assertEqual(simple["removed_count"], row["removed_count"])
            self.assertEqual(simple["truncated"], row["truncated"])

    def test_tokenizer_labeled_as_teaching_approximation(self):
        result = preflight_token_budget("one two", 3)
        self.assertEqual(TOKENIZER_LABEL, "whitespace_teaching_approximation")
        self.assertEqual(result["tokenizer"], TOKENIZER_LABEL)

    def test_cli_fresh_process_scenarios(self):
        default_proc = subprocess.run(
            [sys.executable, str(LAB_DIR / "example.py")],
            check=True,
            capture_output=True,
            text=True,
        )
        for label in ("over_budget", "exact_budget", "empty_input", "zero_budget"):
            self.assertIn(label, default_proc.stdout)
        self.assertIn("whitespace_teaching_approximation", default_proc.stdout)
        self.assertIn("match=True", default_proc.stdout)

        custom_proc = subprocess.run(
            [
                sys.executable,
                str(LAB_DIR / "example.py"),
                "--prompt",
                "one two three four",
                "--budget",
                "3",
            ],
            check=True,
            capture_output=True,
            text=True,
        )
        self.assertIn("retained=['one', 'two', 'three']", custom_proc.stdout)
        self.assertIn("removed_count=1", custom_proc.stdout)
        self.assertIn("truncated=True", custom_proc.stdout)

        invalid_proc = subprocess.run(
            [
                sys.executable,
                str(LAB_DIR / "example.py"),
                "--prompt",
                "one two",
                "--budget",
                "-1",
            ],
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(invalid_proc.returncode, 0)
        self.assertIn("ValueError: budget must be non-negative.", invalid_proc.stderr)


if __name__ == "__main__":
    unittest.main()
