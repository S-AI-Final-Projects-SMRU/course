# R16-T009 Verification Evidence

- **Branch:** `R16-T009`
- **Tool Version:** `Python 3.15.2`

## 1. CLI Fixture & Controlled Experiment Run

Command:

```bash
python3 chapters/en/chapter6/applied-labs/r16-t009/example.py
```

- **Inputs (simulated local fixtures & toy vocabularies):**
  1. `normal`: `same_domain_and_language=True`, `corpus_has_new_script_or_syntax=False`, `training_from_scratch=False`, `target_corpus_ready=True`
  2. `boundary`: `same_domain_and_language=True`, `corpus_has_new_script_or_syntax=True`, `training_from_scratch=True`, `target_corpus_ready=True`
  3. `missing_info`: `same_domain_and_language=None`, `corpus_has_new_script_or_syntax=None`, `training_from_scratch=True`, `target_corpus_ready=False`
  4. Controlled experiment samples: `("def add(x,y): return x+y", "hello world")` across `english_prose_vocab`, `compact_char_fallback`, and `domain_adapted_vocab`
- **Expected output:**
  - `normal` → `decision=reuse_pretrained_tokenizer`
  - `boundary` → `decision=train_new_tokenizer`
  - `missing_info` → `decision=review_missing_info`
  - Experiment trade-off: `english_prose_vocab` (`unknown_rate=0.5`), `compact_char_fallback` (`unknown_rate=0.0`, `avg_tokens_per_sample=17.5`), `domain_adapted_vocab` (`unknown_rate=0.0`, `avg_tokens_per_sample=7.0`)
- **Actual output (exit code 0):**

```text
normal (simulated fixture): decision=reuse_pretrained_tokenizer, missing_facts=[]
boundary (simulated fixture): decision=train_new_tokenizer, missing_facts=[]
missing_info (simulated fixture): decision=review_missing_info, missing_facts=['same_domain_and_language', 'corpus_has_new_script_or_syntax']
experiment english_prose_vocab (simulated toy vocab): vocab_size=3, unknown_rate=0.5, avg_tokens_per_sample=3.0, correctness_ok=True
experiment compact_char_fallback (simulated toy vocab): vocab_size=20, unknown_rate=0.0, avg_tokens_per_sample=17.5, correctness_ok=True
experiment domain_adapted_vocab (simulated toy vocab): vocab_size=12, unknown_rate=0.0, avg_tokens_per_sample=7.0, correctness_ok=True
```

## 2. Individual Fresh-Process & Invalid-Flag Runs

Commands:

```bash
python3 chapters/en/chapter6/applied-labs/r16-t009/example.py --scenario normal
python3 chapters/en/chapter6/applied-labs/r16-t009/example.py --scenario boundary
python3 chapters/en/chapter6/applied-labs/r16-t009/example.py --scenario missing_info
python3 chapters/en/chapter6/applied-labs/r16-t009/example.py --scenario invalid
```

- **Actual output (valid scenario runs, exit code 0):**

```text
normal (simulated fixture): decision=reuse_pretrained_tokenizer, missing_facts=[]
boundary (simulated fixture): decision=train_new_tokenizer, missing_facts=[]
missing_info (simulated fixture): decision=review_missing_info, missing_facts=['same_domain_and_language', 'corpus_has_new_script_or_syntax']
```

- **Actual output (`--scenario invalid`, exit code 2):**

```text
usage: example.py [-h] [--scenario {all,normal,boundary,missing_info}]
example.py: error: argument --scenario: invalid choice: 'invalid' (choose from 'all', 'normal', 'boundary', 'missing_info')
```

## 3. Unit Test Suite

Command:

```bash
python3 -m unittest discover -s chapters/en/chapter6/applied-labs/r16-t009 -p "test_*.py" -v
```

- **Expected:** All 5 tests pass (`Ran 5 tests`) and exit `0`.
- **Actual output (exit code 0):**

```text
test_checker_fails_when_decision_is_deliberately_changed (test_example.TestTokenizerDecisionAndExperiment.test_checker_fails_when_decision_is_deliberately_changed) ... ok
test_cli_fresh_process_scenarios_and_experiment (test_example.TestTokenizerDecisionAndExperiment.test_cli_fresh_process_scenarios_and_experiment) ... ok
test_controlled_experiment_correctness_and_tradeoff (test_example.TestTokenizerDecisionAndExperiment.test_controlled_experiment_correctness_and_tradeoff) ... ok
test_evaluator_handles_non_ready_target_corpus (test_example.TestTokenizerDecisionAndExperiment.test_evaluator_handles_non_ready_target_corpus) ... ok
test_published_scenarios_match_expected_decisions (test_example.TestTokenizerDecisionAndExperiment.test_published_scenarios_match_expected_decisions) ... ok

----------------------------------------------------------------------
Ran 5 tests in 0.090s

OK
```

## 4. Deliberate Wrong-Decision Failure Check

Command (monkeypatches `decide_tokenizer_strategy` and `check_decision_table` evaluator in memory for a single fresh-process run without editing source files):

```bash
python3 -c 'import sys, unittest; sys.path.insert(0, "chapters/en/chapter6/applied-labs/r16-t009"); import example, test_example; bad = lambda _facts: {"decision": "wrong_decision", "missing_facts": []}; example.decide_tokenizer_strategy = bad; test_example.decide_tokenizer_strategy = bad; orig_check = example.check_decision_table; test_example.check_decision_table = lambda s, evaluator=bad: orig_check(s, evaluator=evaluator); res = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromModule(test_example)); sys.exit(0 if res.wasSuccessful() else 1)'
```

- **Expected:** The 2 tests calling `decide_tokenizer_strategy` / `check_decision_table` fail and exit non-zero (`1`), while subprocess, mutation, and experiment tests pass.
- **Actual output (exit code 1):**

```text
test_checker_fails_when_decision_is_deliberately_changed (test_example.TestTokenizerDecisionAndExperiment.test_checker_fails_when_decision_is_deliberately_changed) ... ok
test_cli_fresh_process_scenarios_and_experiment (test_example.TestTokenizerDecisionAndExperiment.test_cli_fresh_process_scenarios_and_experiment) ... ok
test_controlled_experiment_correctness_and_tradeoff (test_example.TestTokenizerDecisionAndExperiment.test_controlled_experiment_correctness_and_tradeoff) ... ok
test_evaluator_handles_non_ready_target_corpus (test_example.TestTokenizerDecisionAndExperiment.test_evaluator_handles_non_ready_target_corpus) ... FAIL
test_published_scenarios_match_expected_decisions (test_example.TestTokenizerDecisionAndExperiment.test_published_scenarios_match_expected_decisions) ... FAIL

======================================================================
FAIL: test_evaluator_handles_non_ready_target_corpus (test_example.TestTokenizerDecisionAndExperiment.test_evaluator_handles_non_ready_target_corpus)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/Users/slime/explore/S&AI_Final_Project/chapters/en/chapter6/applied-labs/r16-t009/test_example.py", line 89, in test_evaluator_handles_non_ready_target_corpus
    self.assertEqual(out["decision"], "review_missing_info")
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: 'wrong_decision' != 'review_missing_info'
- wrong_decision
+ review_missing_info


======================================================================
FAIL: test_published_scenarios_match_expected_decisions (test_example.TestTokenizerDecisionAndExperiment.test_published_scenarios_match_expected_decisions)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/Users/slime/explore/S&AI_Final_Project/chapters/en/chapter6/applied-labs/r16-t009/test_example.py", line 22, in test_published_scenarios_match_expected_decisions
    rows = check_decision_table(get_scenarios())
  File "<string>", line 1, in <lambda>
    ...
AssertionError: Decision mismatch for 'normal': expected 'reuse_pretrained_tokenizer', got 'wrong_decision'.

----------------------------------------------------------------------
Ran 5 tests in 0.089s

FAILED (failures=2)
```
