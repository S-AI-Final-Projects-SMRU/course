# R16-T002 Verification Evidence

- **Branch:** `R16-T002`
- **Tool Version:** `Python 3.15.2`

## 1. CLI Fixture Run (Default Report Mode)

Command:

```bash
python3 chapters/en/chapter8/applied-labs/r16-t002/example.py
```

- **Inputs (simulated fixtures):**
  1. `valid`: `["tok"]` (`1` token — smallest valid)
  2. `boundary`: `["tok"] * 512` (`512` tokens — exact upper boundary)
  3. `invalid`: `["tok"] * 513` (`513` tokens — smallest invalid triggering `IndexError`)
- **Expected output:**
  - `valid` and `boundary` report `status=ok`, and `invalid` produces a 5-field report (`environment`, `exact_command`, `expected_result`, `actual_result`, `traceback`) without secrets.
- **Actual output (exit code 0):**

```text
valid (simulated): status=ok, token_count=1, max_length=512
boundary (simulated): status=ok, token_count=512, max_length=512
invalid (simulated): token_count=513, max_length=512
environment: Python 3.15.2 (Darwin arm64), local-simulated-model (no external API or secrets)
exact_command: python3 chapters/en/chapter8/applied-labs/r16-t002/example.py --case invalid
expected_result: Forward pass succeeds when 1 <= token_count <= 512 (simulated DistilBERT max_length).
actual_result: Raised IndexError: index out of range in self: sequence length 513 exceeds max_length 512
traceback:
Traceback (most recent call last):
  File "/Users/slime/explore/S&AI_Final_Project/chapters/en/chapter8/applied-labs/r16-t002/example.py", line 53, in build_error_report
    result = simulate_forward_pass(tokens, max_length=max_length)
  File "/Users/slime/explore/S&AI_Final_Project/chapters/en/chapter8/applied-labs/r16-t002/example.py", line 26, in simulate_forward_pass
    raise IndexError(
    ...<2 lines>...
    )
IndexError: index out of range in self: sequence length 513 exceeds max_length 512
```

## 2. Fresh-Process Failure vs. Triggering-Input Removal

Commands:

```bash
python3 chapters/en/chapter8/applied-labs/r16-t002/example.py --case invalid
python3 chapters/en/chapter8/applied-labs/r16-t002/example.py --case boundary
python3 chapters/en/chapter8/applied-labs/r16-t002/example.py --case valid
```

- **Expected:** `--case invalid` deterministically raises `IndexError` and exits non-zero; removing the 513th token (`--case boundary`) and testing `--case valid` both succeed with exit code `0`.
- **Actual output (`--case invalid`, exit code 1):**

```text
Traceback (most recent call last):
  File "/Users/slime/explore/S&AI_Final_Project/chapters/en/chapter8/applied-labs/r16-t002/example.py", line 123, in <module>
    main()
    ~~~~^^
  File "/Users/slime/explore/S&AI_Final_Project/chapters/en/chapter8/applied-labs/r16-t002/example.py", line 99, in main
    result = simulate_forward_pass(fixtures[args.case])
  File "/Users/slime/explore/S&AI_Final_Project/chapters/en/chapter8/applied-labs/r16-t002/example.py", line 26, in simulate_forward_pass
    raise IndexError(
    ...<2 lines>...
    )
IndexError: index out of range in self: sequence length 513 exceeds max_length 512
```

- **Actual output (`--case boundary` and `--case valid`, exit code 0):**

```text
boundary (simulated): status=ok, token_count=512, max_length=512
valid (simulated): status=ok, token_count=1, max_length=512
```

## 3. Unit Test Suite

Command:

```bash
python3 -m unittest discover -s chapters/en/chapter8/applied-labs/r16-t002 -p "test_*.py" -v
```

- **Expected:** All 8 tests pass (smallest valid, boundary, invalid, triggering-token removal, invalid arguments, 5-field secret-free report, report without trigger, and fresh-process CLI checks) and exit `0`.
- **Actual output (exit code 0):**

```text
test_boundary_max_length_succeeds (test_example.TestReproducibleErrorFixture.test_boundary_max_length_succeeds) ... ok
test_cli_fresh_process_report_and_boundary_modes (test_example.TestReproducibleErrorFixture.test_cli_fresh_process_report_and_boundary_modes) ... ok
test_rejects_empty_tokens_and_non_positive_max_length (test_example.TestReproducibleErrorFixture.test_rejects_empty_tokens_and_non_positive_max_length) ... ok
test_removing_triggering_token_succeeds (test_example.TestReproducibleErrorFixture.test_removing_triggering_token_succeeds) ... ok
test_smallest_invalid_exceeds_boundary_and_raises_index_error (test_example.TestReproducibleErrorFixture.test_smallest_invalid_exceeds_boundary_and_raises_index_error) ... ok
test_smallest_valid_single_token_succeeds (test_example.TestReproducibleErrorFixture.test_smallest_valid_single_token_succeeds) ... ok
test_structured_report_contains_all_five_fields_without_secrets (test_example.TestReproducibleErrorFixture.test_structured_report_contains_all_five_fields_without_secrets) ... ok
test_structured_report_succeeds_without_triggering_input (test_example.TestReproducibleErrorFixture.test_structured_report_succeeds_without_triggering_input) ... ok

----------------------------------------------------------------------
Ran 8 tests in 0.170s

OK
```

## 4. Deliberate Wrong-Result Failure Check

Command (monkeypatches `simulate_forward_pass` in memory for a single fresh-process run without editing source files):

```bash
python3 -c '
import sys, unittest
sys.path.insert(0, "chapters/en/chapter8/applied-labs/r16-t002")
import test_example
test_example.simulate_forward_pass = lambda tokens, max_length=512: {"status": "ok", "token_count": len(tokens), "max_length": max_length, "simulated": True}
res = unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.loadTestsFromModule(test_example))
sys.exit(0 if res.wasSuccessful() else 1)
'
```

- **Expected:** Suite fails and exits non-zero when `simulate_forward_pass` accepts invalid inputs instead of raising.
- **Actual output (exit code 1):**

```text
..F.F...
======================================================================
FAIL: test_rejects_empty_tokens_and_non_positive_max_length (test_example.TestReproducibleErrorFixture.test_rejects_empty_tokens_and_non_positive_max_length)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/Users/slime/explore/S&AI_Final_Project/chapters/en/chapter8/applied-labs/r16-t002/test_example.py", line 51, in test_rejects_empty_tokens_and_non_positive_max_length
    with self.assertRaises(ValueError):
         ~~~~~~~~~~~~~~~~~^^^^^^^^^^^^
AssertionError: ValueError not raised

======================================================================
FAIL: test_smallest_invalid_exceeds_boundary_and_raises_index_error (test_example.TestReproducibleErrorFixture.test_smallest_invalid_exceeds_boundary_and_raises_index_error)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/Users/slime/explore/S&AI_Final_Project/chapters/en/chapter8/applied-labs/r16-t002/test_example.py", line 37, in test_smallest_invalid_exceeds_boundary_and_raises_index_error
    with self.assertRaises(IndexError) as ctx:
         ~~~~~~~~~~~~~~~~~^^^^^^^^^^^^
AssertionError: IndexError not raised

----------------------------------------------------------------------
Ran 8 tests in 0.162s

FAILED (failures=2)
```
