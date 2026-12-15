"""Unit tests for the R16-T009 decision table checker and controlled experiment."""

from copy import deepcopy
from pathlib import Path
import subprocess
import sys
import unittest

LAB_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB_DIR))

from example import (  # noqa: E402
    check_decision_table,
    decide_tokenizer_strategy,
    get_scenarios,
    run_controlled_experiment,
)


class TestTokenizerDecisionAndExperiment(unittest.TestCase):
    def test_published_scenarios_match_expected_decisions(self):
        rows = check_decision_table(get_scenarios())
        decisions = {row["scenario_id"]: row["decision"] for row in rows}
        self.assertEqual(
            decisions,
            {
                "normal": "reuse_pretrained_tokenizer",
                "boundary": "train_new_tokenizer",
                "missing_info": "review_missing_info",
            },
        )

    def test_checker_fails_when_decision_is_deliberately_changed(self):
        mutated = [dict(s) for s in deepcopy(get_scenarios())]
        mutated[0]["expected_decision"] = "train_new_tokenizer"
        with self.assertRaises(AssertionError):
            check_decision_table(mutated)

        with self.assertRaises(AssertionError):
            check_decision_table(
                get_scenarios(),
                evaluator=lambda _facts: {"decision": "wrong_decision", "missing_facts": []},
            )

    def test_controlled_experiment_correctness_and_tradeoff(self):
        results = {row["config_id"]: row for row in run_controlled_experiment()}
        self.assertEqual(len(results), 3)

        prose = results["english_prose_vocab"]
        char_fb = results["compact_char_fallback"]
        adapted = results["domain_adapted_vocab"]

        self.assertGreater(prose["unknown_rate"], 0.0)
        self.assertEqual(char_fb["unknown_rate"], 0.0)
        self.assertEqual(adapted["unknown_rate"], 0.0)
        self.assertGreater(char_fb["avg_tokens_per_sample"], adapted["avg_tokens_per_sample"])
        self.assertGreater(adapted["vocab_size"], prose["vocab_size"])

    def test_cli_fresh_process_scenarios_and_experiment(self):
        proc = subprocess.run(
            [sys.executable, str(LAB_DIR / "example.py")],
            check=True,
            capture_output=True,
            text=True,
        )
        self.assertIn("normal (simulated fixture): decision=reuse_pretrained_tokenizer", proc.stdout)
        self.assertIn("boundary (simulated fixture): decision=train_new_tokenizer", proc.stdout)
        self.assertIn("missing_info (simulated fixture): decision=review_missing_info", proc.stdout)
        self.assertIn("experiment english_prose_vocab (simulated toy vocab):", proc.stdout)
        self.assertIn("experiment compact_char_fallback (simulated toy vocab):", proc.stdout)
        self.assertIn("experiment domain_adapted_vocab (simulated toy vocab):", proc.stdout)

        invalid = subprocess.run(
            [sys.executable, str(LAB_DIR / "example.py"), "--scenario", "invalid"],
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(invalid.returncode, 0)

    def test_evaluator_handles_non_ready_target_corpus(self):
        out = decide_tokenizer_strategy(
            {
                "same_domain_and_language": False,
                "corpus_has_new_script_or_syntax": True,
                "training_from_scratch": True,
                "target_corpus_ready": False,
            }
        )
        self.assertEqual(out["decision"], "review_missing_info")


if __name__ == "__main__":
    unittest.main()
