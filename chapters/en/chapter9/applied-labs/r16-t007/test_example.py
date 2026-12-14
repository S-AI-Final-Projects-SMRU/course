"""Regression tests for the R16-T007 UI callback contract and worked example."""

from copy import deepcopy
from pathlib import Path
import subprocess
import sys
import unittest

LAB_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB_DIR))

from example import (  # noqa: E402
    WORKED_EXAMPLES,
    analyze_text,
    analyze_text_worked,
    check_worked_examples,
    validate_output_schema,
)


class TestInterfaceCallbackWorkedExample(unittest.TestCase):
    def test_published_worked_examples_regression(self):
        check_worked_examples(WORKED_EXAMPLES, callback=analyze_text)
        for case in WORKED_EXAMPLES:
            with self.subTest(scenario=case["scenario"]):
                if "expected_error" in case:
                    with self.assertRaises(case["expected_error"]) as ctx:
                        analyze_text(case["input"])
                    self.assertEqual(str(ctx.exception), case["expected_message"])
                else:
                    trace = analyze_text_worked(case["input"])
                    self.assertEqual(trace["tokens"], case["tokens"])
                    self.assertEqual(trace["unique_tokens"], case["unique_tokens"])
                    self.assertEqual(trace["output"], case["expected_output"])
                    self.assertEqual(analyze_text(case["input"]), case["expected_output"])

    def test_mutated_expected_output_raises_assertion_error(self):
        mutated_cases = deepcopy(WORKED_EXAMPLES)
        mutated_cases[0]["expected_output"] = {"word_count": 999, "unique_count": 2}
        with self.assertRaises(AssertionError):
            check_worked_examples(mutated_cases)

    def test_whitespace_boundary_and_nonstring_variants(self):
        self.assertEqual(analyze_text("   \t\n "), {"word_count": 0, "unique_count": 0})
        for bad_input in (None, 3.14, ["red", "apple"], {"text": "red"}):
            with self.subTest(bad_input=bad_input):
                with self.assertRaises(TypeError):
                    analyze_text(bad_input)

    def test_output_schema_validator_rejects_invalid_shapes(self):
        bad_outputs = [
            ("not a dict", TypeError),
            ({"word_count": 1}, ValueError),
            ({"word_count": False, "unique_count": 0}, TypeError),
            ({"word_count": -1, "unique_count": 0}, ValueError),
            ({"word_count": 1, "unique_count": 2}, ValueError),
        ]
        for bad_output, exc_type in bad_outputs:
            with self.subTest(bad_output=bad_output):
                with self.assertRaises(exc_type):
                    validate_output_schema(bad_output)

    def test_cli_fresh_process_matches_published_worked_examples(self):
        proc = subprocess.run(
            [sys.executable, str(LAB_DIR / "example.py")],
            check=True,
            capture_output=True,
            text=True,
        )
        self.assertIn(
            "normal (simulated local callback): input='red red apple' -> "
            "tokens=['red', 'red', 'apple'] -> word_count=3, unique_count=2",
            proc.stdout,
        )
        self.assertIn(
            "empty (simulated local callback): input='' -> tokens=[] -> "
            "word_count=0, unique_count=0",
            proc.stdout,
        )
        self.assertIn(
            "nonstring (simulated local callback): input=123 -> "
            "rejected (Expected str input, got int.)",
            proc.stdout,
        )

        invalid = subprocess.run(
            [sys.executable, str(LAB_DIR / "example.py"), "--scenario", "invalid"],
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(invalid.returncode, 0)


if __name__ == "__main__":
    unittest.main()
