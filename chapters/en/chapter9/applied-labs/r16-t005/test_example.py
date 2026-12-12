"""Unit tests for the R16-T005 UI callback contract and offline service adapter."""

from pathlib import Path
import subprocess
import sys
import unittest

LAB_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB_DIR))

from example import (  # noqa: E402
    local_text_adapter,
    run_text_analysis_callback,
)


class TestUiCallbackContract(unittest.TestCase):
    def test_normal_input_returns_expected_counts(self):
        result = run_text_analysis_callback("red red apple")
        self.assertEqual(result, {"word_count": 3, "unique_count": 2})

    def test_empty_and_whitespace_inputs_return_zeros(self):
        for blank in ("", "   \t\n"):
            with self.subTest(blank=blank):
                self.assertEqual(
                    run_text_analysis_callback(blank),
                    {"word_count": 0, "unique_count": 0},
                )

    def test_nonstring_input_is_rejected_without_calling_service(self):
        called = False

        def spy_service(text):
            nonlocal called
            called = True
            return local_text_adapter(text)

        for invalid in (None, 123, ["red", "apple"], {"text": "red"}):
            with self.subTest(invalid=invalid):
                with self.assertRaises(TypeError):
                    run_text_analysis_callback(invalid, service=spy_service)
        self.assertFalse(called)

    def test_custom_callable_adapter_and_output_schema_validation(self):
        custom = run_text_analysis_callback(
            "ignored",
            service=lambda _text: {"word_count": 4, "unique_count": 2},
        )
        self.assertEqual(custom, {"word_count": 4, "unique_count": 2})

        with self.assertRaises(TypeError):
            run_text_analysis_callback("ok", service="not_callable")

        bad_outputs = [
            ("not a dict", TypeError),
            ({"word_count": 1}, ValueError),
            ({"word_count": True, "unique_count": 1}, TypeError),
            ({"word_count": -1, "unique_count": 0}, ValueError),
            ({"word_count": 1, "unique_count": 2}, ValueError),
        ]
        for bad_output, exc_type in bad_outputs:
            with self.subTest(bad_output=bad_output):
                with self.assertRaises(exc_type):
                    run_text_analysis_callback("ok", service=lambda _t, o=bad_output: o)

    def test_cli_fresh_process_scenarios(self):
        proc = subprocess.run(
            [sys.executable, str(LAB_DIR / "example.py")],
            check=True,
            capture_output=True,
            text=True,
        )
        self.assertIn(
            "normal (simulated local adapter): input='red red apple' -> word_count=3, unique_count=2",
            proc.stdout,
        )
        self.assertIn(
            "empty (simulated local adapter): input='' -> word_count=0, unique_count=0",
            proc.stdout,
        )
        self.assertIn(
            "nonstring (simulated local adapter): input=123 -> rejected",
            proc.stdout,
        )

        invalid_flag = subprocess.run(
            [sys.executable, str(LAB_DIR / "example.py"), "--scenario", "invalid"],
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(invalid_flag.returncode, 0)


if __name__ == "__main__":
    unittest.main()
