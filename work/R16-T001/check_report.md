# R16-T001 Verification Evidence

- **Branch:** `R16-T001`
- **Tool Version:** `Python 3.15.2`

## 1. CLI Fixture Run

Command:

```bash
python3 chapters/en/chapter3/applied-labs/r16-t001/example.py
```

- **Inputs (simulated fixtures):**
  1. `train_losses=[0.8, 0.5, 0.3]`, `val_losses=[0.9, 0.6, 0.7]`
  2. `train_losses=[0.8, 0.5, 0.3]`, `val_losses=[0.9, 0.6, 0.4]`
- **Expected output:**
  - Fixture 1 flags `diverging=True`, `status=overfitting_divergence`, `last_step=3`, `train_delta=-0.2`, `val_delta=0.1`
  - Fixture 2 flags `diverging=False`, `status=no_divergence`, `last_step=3`, `train_delta=-0.2`, `val_delta=-0.2`
- **Actual output (exit code 0):**

```text
diverging_fixture (simulated): diverging=True, status=overfitting_divergence, last_step=3, train_delta=-0.2, val_delta=0.1
healthy_fixture (simulated): diverging=False, status=no_divergence, last_step=3, train_delta=-0.2, val_delta=-0.2
```

## 2. Unit Test Suite

Command:

```bash
python3 -m unittest discover -s chapters/en/chapter3/applied-labs/r16-t001 -p "test_*.py" -v
```

- **Expected:** All 7 tests pass (normal, boundary, failure, and fresh-process CLI scenarios) and exit 0; any assertion failure exits non-zero.
- **Actual output (exit code 0):**

```text
test_both_decreasing_does_not_flag_divergence (test_example.TestDiagnoseLearningCurve.test_both_decreasing_does_not_flag_divergence) ... ok
test_cli_fresh_process_output (test_example.TestDiagnoseLearningCurve.test_cli_fresh_process_output) ... ok
test_flags_divergence_on_last_step (test_example.TestDiagnoseLearningCurve.test_flags_divergence_on_last_step) ... ok
test_flat_validation_loss_does_not_flag_divergence (test_example.TestDiagnoseLearningCurve.test_flat_validation_loss_does_not_flag_divergence) ... ok
test_minimum_two_step_boundary (test_example.TestDiagnoseLearningCurve.test_minimum_two_step_boundary) ... ok
test_rejects_fewer_than_two_steps (test_example.TestDiagnoseLearningCurve.test_rejects_fewer_than_two_steps) ... ok
test_rejects_mismatched_lengths (test_example.TestDiagnoseLearningCurve.test_rejects_mismatched_lengths) ... ok

----------------------------------------------------------------------
Ran 7 tests in 0.026s

OK
```

## 3. Deliberate Wrong-Result Failure Check

Command (monkeypatches `diagnose_learning_curve` in memory for a single fresh-process run without editing source files):

```bash
python3 -c '
import sys, unittest
sys.path.insert(0, "chapters/en/chapter3/applied-labs/r16-t001")
import test_example
orig = test_example.diagnose_learning_curve
test_example.diagnose_learning_curve = lambda t, v: {**orig(t, v), "diverging": False}
res = unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.loadTestsFromModule(test_example))
sys.exit(0 if res.wasSuccessful() else 1)
'
```

- **Expected:** Suite fails and exits non-zero when `diverging` is forced to `False`.
- **Actual output (exit code 1):**

```text
..F.F..
======================================================================
FAIL: test_flags_divergence_on_last_step (test_example.TestDiagnoseLearningCurve.test_flags_divergence_on_last_step)
...
AssertionError: False is not true

======================================================================
FAIL: test_minimum_two_step_boundary (test_example.TestDiagnoseLearningCurve.test_minimum_two_step_boundary)
...
AssertionError: False is not true

----------------------------------------------------------------------
Ran 7 tests in 0.026s

FAILED (failures=2)
```
