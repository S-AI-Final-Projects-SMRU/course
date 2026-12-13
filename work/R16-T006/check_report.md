# R16-T006 Verification Evidence

- **Branch:** `R16-T006`
- **Tool Version:** `Python 3.15.2`

## 1. CLI Fixture Run (Normal, Boundary, and Missing-Info Scenarios)

Command:

```bash
python3 chapters/en/chapter4/applied-labs/r16-t006/example.py
```

- **Inputs (simulated local fixtures):**
  1. `normal`: `checkpoint="camembert-base"`, `target_task="fill-mask"`, `checkpoint_task="fill-mask"`, `has_model_card_limits=True`, `prefer_auto_class=True`
  2. `boundary`: `checkpoint="camembert-base"`, `target_task="text-classification"`, `checkpoint_task="fill-mask"`, `has_model_card_limits=True`, `prefer_auto_class=True`
  3. `missing_info`: `checkpoint="camembert-base"`, `target_task="fill-mask"`, `checkpoint_task=""`, `has_model_card_limits=None`, `prefer_auto_class=True`
- **Expected output:**
  - `normal` → `decision=use_auto_class, missing_facts=[], equivalent=True`
  - `boundary` → `decision=reject_task_mismatch, missing_facts=[], equivalent=True`
  - `missing_info` → `decision=review_missing_info, missing_facts=['checkpoint_task', 'has_model_card_limits'], equivalent=True`
- **Actual output (exit code 0):**

```text
normal (simulated local fixture): decision=use_auto_class, missing_facts=[], equivalent=True
boundary (simulated local fixture): decision=reject_task_mismatch, missing_facts=[], equivalent=True
missing_info (simulated local fixture): decision=review_missing_info, missing_facts=['checkpoint_task', 'has_model_card_limits'], equivalent=True
```

## 2. Individual Fresh-Process & Invalid-Flag Runs

Commands:

```bash
python3 chapters/en/chapter4/applied-labs/r16-t006/example.py --scenario normal
python3 chapters/en/chapter4/applied-labs/r16-t006/example.py --scenario boundary
python3 chapters/en/chapter4/applied-labs/r16-t006/example.py --scenario missing_info
python3 chapters/en/chapter4/applied-labs/r16-t006/example.py --scenario invalid
```

- **Actual output (valid scenario runs, exit code 0):**

```text
normal (simulated local fixture): decision=use_auto_class, missing_facts=[], equivalent=True
boundary (simulated local fixture): decision=reject_task_mismatch, missing_facts=[], equivalent=True
missing_info (simulated local fixture): decision=review_missing_info, missing_facts=['checkpoint_task', 'has_model_card_limits'], equivalent=True
```

- **Actual output (`--scenario invalid`, exit code 2):**

```text
usage: example.py [-h] [--scenario {all,normal,boundary,missing_info}]
example.py: error: argument --scenario: invalid choice: 'invalid' (choose from 'all', 'normal', 'boundary', 'missing_info')
```

## 3. Unit Test Suite

Command:

```bash
python3 -m unittest discover -s chapters/en/chapter4/applied-labs/r16-t006 -p "test_*.py" -v
```

- **Expected:** All 4 tests pass (`Ran 4 tests`) and exit `0`.
- **Actual output (exit code 0):**

```text
test_checker_fails_when_decision_is_deliberately_changed (test_example.TestPretrainedDecisionTable.test_checker_fails_when_decision_is_deliberately_changed) ... ok
test_cli_fresh_process_scenarios (test_example.TestPretrainedDecisionTable.test_cli_fresh_process_scenarios) ... ok
test_extracted_find_missing_facts_and_before_after_equivalence (test_example.TestPretrainedDecisionTable.test_extracted_find_missing_facts_and_before_after_equivalence) ... ok
test_published_scenarios_match_expected_decisions (test_example.TestPretrainedDecisionTable.test_published_scenarios_match_expected_decisions) ... ok

----------------------------------------------------------------------
Ran 4 tests in 0.089s

OK
```

## 4. Deliberate Wrong-Decision Failure Check

Command (monkeypatches `check_decision_table` evaluator in memory for a single fresh-process run without editing source files):

```bash
python3 -c 'import sys, unittest; sys.path.insert(0, "chapters/en/chapter4/applied-labs/r16-t006"); import example, test_example; orig = example.decide_pretrained_refactored; test_example.check_decision_table = lambda scenarios, evaluator=None: orig and example.check_decision_table(scenarios, evaluator=lambda _f: {"decision": "wrong_decision", "missing_facts": []}); res = unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.loadTestsFromModule(test_example)); sys.exit(0 if res.wasSuccessful() else 1)'
```

- **Expected:** Assertion fails on mismatched decision and test runner exits non-zero (`1`).
- **Actual output (exit code 1):**

```text
...F
======================================================================
FAIL: test_published_scenarios_match_expected_decisions (test_example.TestPretrainedDecisionTable.test_published_scenarios_match_expected_decisions)
...
AssertionError: Decision mismatch for 'normal': expected 'use_auto_class', got 'wrong_decision'.

----------------------------------------------------------------------
Ran 4 tests in 0.088s

FAILED (failures=1)
```
