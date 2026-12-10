# R16-T004 Verification Evidence

- **Branch:** `R16-T004`
- **Tool Version:** `Python 3.15.2`

## 1. CLI Fixture Run (All Three Fictional Scenarios)

Command:

```bash
python3 chapters/en/chapter3/applied-labs/r16-t004/example.py
```

- **Inputs (fictional simulated scenarios):**
  1. `complete_pass`: complete `asset`, `threat`, `control`, `residual_risk` with aligned threat/control terms (`model`, `weights`)
  2. `missing_asset_fail`: empty `asset=""`
  3. `unrelated_control_review`: complete fields with unrelated UI dark-theme control
- **Expected output:**
  - `complete_pass` → `status=pass`, `invariant_ok=True`
  - `missing_asset_fail` → `status=fail`, `missing=['asset']`, `invariant_ok=True`
  - `unrelated_control_review` → `status=review`, `overlap=[]`, `invariant_ok=True`
- **Actual output (exit code 0):**

```text
complete_pass (simulated): status=pass, missing=[], overlap=['model', 'weights'], invariant_ok=True, trace=[required_fields_check=pending -> threat_control_alignment_check=pending -> finalize_verdict=pass]
missing_asset_fail (simulated): status=fail, missing=['asset'], overlap=[], invariant_ok=True, trace=[required_fields_check=fail -> threat_control_alignment_check=fail -> finalize_verdict=fail]
unrelated_control_review (simulated): status=review, missing=[], overlap=[], invariant_ok=True, trace=[required_fields_check=pending -> threat_control_alignment_check=review -> finalize_verdict=review]
```

## 2. Individual Fresh-Process & Invalid-Flag Runs

Commands:

```bash
python3 chapters/en/chapter3/applied-labs/r16-t004/example.py --scenario complete_pass
python3 chapters/en/chapter3/applied-labs/r16-t004/example.py --scenario missing_asset_fail
python3 chapters/en/chapter3/applied-labs/r16-t004/example.py --scenario unrelated_control_review
python3 chapters/en/chapter3/applied-labs/r16-t004/example.py --scenario invalid_name
```

- **Actual output (valid scenario runs, exit code 0):**

```text
complete_pass (simulated): status=pass, missing=[], overlap=['model', 'weights'], invariant_ok=True, trace=[required_fields_check=pending -> threat_control_alignment_check=pending -> finalize_verdict=pass]
missing_asset_fail (simulated): status=fail, missing=['asset'], overlap=[], invariant_ok=True, trace=[required_fields_check=fail -> threat_control_alignment_check=fail -> finalize_verdict=fail]
unrelated_control_review (simulated): status=review, missing=[], overlap=[], invariant_ok=True, trace=[required_fields_check=pending -> threat_control_alignment_check=review -> finalize_verdict=review]
```

- **Actual output (`--scenario invalid_name`, exit code 2):**

```text
usage: example.py [-h]
                  [--scenario {all,complete_pass,missing_asset_fail,unrelated_control_review}]
example.py: error: argument --scenario: invalid choice: 'invalid_name' (choose from 'all', 'complete_pass', 'missing_asset_fail', 'unrelated_control_review')
```

## 3. Unit Test Suite

Command:

```bash
python3 -m unittest discover -s chapters/en/chapter3/applied-labs/r16-t004 -p "test_*.py" -v
```

- **Expected:** All 6 tests pass (complete pass, missing-asset fail, unrelated-control review, trace & invariant verification, invariant corruption detection, and fresh-process CLI checks) and exit `0`.
- **Actual output (exit code 0):**

```text
test_cli_fresh_process_scenarios (test_example.TestSecurityScenarioRubric.test_cli_fresh_process_scenarios) ... ok
test_complete_scenario_passes (test_example.TestSecurityScenarioRubric.test_complete_scenario_passes) ... ok
test_intermediate_trace_and_invariant_hold_for_all_scenarios (test_example.TestSecurityScenarioRubric.test_intermediate_trace_and_invariant_hold_for_all_scenarios) ... ok
test_invariant_detects_corrupted_trace_or_final_status (test_example.TestSecurityScenarioRubric.test_invariant_detects_corrupted_trace_or_final_status) ... ok
test_missing_asset_scenario_fails (test_example.TestSecurityScenarioRubric.test_missing_asset_scenario_fails) ... ok
test_unrelated_control_flagged_for_review (test_example.TestSecurityScenarioRubric.test_unrelated_control_flagged_for_review) ... ok

----------------------------------------------------------------------
Ran 6 tests in 0.219s

OK
```

## 4. Deliberate Wrong-Result Failure Check

Command (monkeypatches `evaluate_scenario` in memory for a single fresh-process run without editing source files):

```bash
python3 -c '
import sys, unittest
sys.path.insert(0, "chapters/en/chapter3/applied-labs/r16-t004")
import test_example
orig = test_example.evaluate_scenario
test_example.evaluate_scenario = lambda s: {**orig(s), "status": "pass"}
res = unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.loadTestsFromModule(test_example))
sys.exit(0 if res.wasSuccessful() else 1)
'
```

- **Expected:** Suite fails and exits non-zero when `status` is forced to `"pass"`, triggering both verdict failures and the trace-to-output invariant assertion.
- **Actual output (exit code 1):**

```text
..F.FF
======================================================================
FAIL: test_intermediate_trace_and_invariant_hold_for_all_scenarios (test_example.TestSecurityScenarioRubric.test_intermediate_trace_and_invariant_hold_for_all_scenarios)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/Users/slime/explore/S&AI_Final_Project/chapters/en/chapter3/applied-labs/r16-t004/test_example.py", line 47, in test_intermediate_trace_and_invariant_hold_for_all_scenarios
    self.assertTrue(verify_trace_invariant(result))
                    ~~~~~~~~~~~~~~~~~~~~~~^^^^^^^^
  File "/Users/slime/explore/S&AI_Final_Project/chapters/en/chapter3/applied-labs/r16-t004/example.py", line 145, in verify_trace_invariant
    raise AssertionError("Final status disagrees with final trace state.")
AssertionError: Final status disagrees with final trace state.

======================================================================
FAIL: test_missing_asset_scenario_fails (test_example.TestSecurityScenarioRubric.test_missing_asset_scenario_fails)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/Users/slime/explore/S&AI_Final_Project/chapters/en/chapter3/applied-labs/r16-t004/test_example.py", line 32, in test_missing_asset_scenario_fails
    self.assertEqual(result["status"], "fail")
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: 'pass' != 'fail'
- pass
+ fail


======================================================================
FAIL: test_unrelated_control_flagged_for_review (test_example.TestSecurityScenarioRubric.test_unrelated_control_flagged_for_review)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/Users/slime/explore/S&AI_Final_Project/chapters/en/chapter3/applied-labs/r16-t004/test_example.py", line 39, in test_unrelated_control_flagged_for_review
    self.assertEqual(result["status"], "review")
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: 'pass' != 'review'
- pass
+ review


----------------------------------------------------------------------
Ran 6 tests in 0.221s

FAILED (failures=3)
```
