"""Unit tests for the R16-T001 learning-curve divergence example."""

from pathlib import Path
import subprocess
import sys
import unittest

LAB_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB_DIR))

from example import diagnose_learning_curve  # noqa: E402


class TestDiagnoseLearningCurve(unittest.TestCase):
    def test_flags_divergence_on_last_step(self):
        result = diagnose_learning_curve([0.8, 0.5, 0.3], [0.9, 0.6, 0.7])
        self.assertTrue(result["diverging"])
        self.assertEqual(result["status"], "overfitting_divergence")
        self.assertEqual(result["last_step"], 3)
        self.assertEqual(result["train_delta"], -0.2)
        self.assertEqual(result["val_delta"], 0.1)

    def test_both_decreasing_does_not_flag_divergence(self):
        result = diagnose_learning_curve([0.8, 0.5, 0.3], [0.9, 0.6, 0.4])
        self.assertFalse(result["diverging"])
        self.assertEqual(result["status"], "no_divergence")
        self.assertEqual(result["last_step"], 3)

    def test_minimum_two_step_boundary(self):
        result = diagnose_learning_curve([0.8, 0.5], [0.7, 0.9])
        self.assertTrue(result["diverging"])
        self.assertEqual(result["last_step"], 2)

    def test_flat_validation_loss_does_not_flag_divergence(self):
        result = diagnose_learning_curve([0.8, 0.5, 0.3], [0.9, 0.6, 0.6])
        self.assertFalse(result["diverging"])
        self.assertEqual(result["status"], "no_divergence")

    def test_rejects_fewer_than_two_steps(self):
        with self.assertRaises(ValueError):
            diagnose_learning_curve([0.8], [0.9])

    def test_rejects_mismatched_lengths(self):
        with self.assertRaises(ValueError):
            diagnose_learning_curve([0.8, 0.5], [0.9])

    def test_cli_fresh_process_output(self):
        proc = subprocess.run(
            [sys.executable, str(LAB_DIR / "example.py")],
            check=True,
            capture_output=True,
            text=True,
        )
        self.assertIn("diverging=True", proc.stdout)
        self.assertIn("diverging=False", proc.stdout)


if __name__ == "__main__":
    unittest.main()
