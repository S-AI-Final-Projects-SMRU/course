# R16-T005 Verification Evidence

- **Branch:** `R16-T005`
- **Tool Version:** `Python 3.15.2`

## 1. CLI Fixture Run (Normal, Boundary, and Non-String Scenarios)

Command:

```bash
python3 chapters/en/chapter9/applied-labs/r16-t005/example.py
```

- **Inputs (simulated local adapter):**
  1. `normal`: `"red red apple"`
  2. `empty`: `""`
  3. `nonstring`: `123`
- **Expected output:**
  - `normal` → `word_count=3, unique_count=2`
  - `empty` → `word_count=0, unique_count=0`
  - `nonstring` → rejected (`Expected str input, got int.`)
- **Actual output (exit code 0):**

```text
normal (simulated local adapter): input='red red apple' -> word_count=3, unique_count=2
empty (simulated local adapter): input='' -> word_count=0, unique_count=0
nonstring (simulated local adapter): input=123 -> rejected (Expected str input, got int.)
```

## 2. Individual Fresh-Process & Invalid-Flag Runs

Commands:

```bash
python3 chapters/en/chapter9/applied-labs/r16-t005/example.py --scenario normal
python3 chapters/en/chapter9/applied-labs/r16-t005/example.py --scenario empty
python3 chapters/en/chapter9/applied-labs/r16-t005/example.py --scenario nonstring
python3 chapters/en/chapter9/applied-labs/r16-t005/example.py --scenario invalid
```

- **Actual output (valid scenario runs, exit code 0):**

```text
normal (simulated local adapter): input='red red apple' -> word_count=3, unique_count=2
empty (simulated local adapter): input='' -> word_count=0, unique_count=0
nonstring (simulated local adapter): input=123 -> rejected (Expected str input, got int.)
```

- **Actual output (`--scenario invalid`, exit code 2):**

```text
usage: example.py [-h] [--scenario {all,normal,empty,nonstring}]
example.py: error: argument --scenario: invalid choice: 'invalid' (choose from 'all', 'normal', 'empty', 'nonstring')
```

## 3. Unit Test Suite

Command:

```bash
python3 -m unittest discover -s chapters/en/chapter9/applied-labs/r16-t005 -p "test_*.py" -v
```

- **Expected:** All 5 tests pass (`Ran 5 tests`) and exit `0`.
- **Actual output (exit code 0):**

```text
test_cli_fresh_process_scenarios (test_example.TestUiCallbackContract.test_cli_fresh_process_scenarios) ... ok
test_custom_callable_adapter_and_output_schema_validation (test_example.TestUiCallbackContract.test_custom_callable_adapter_and_output_schema_validation) ... ok
test_empty_and_whitespace_inputs_return_zeros (test_example.TestUiCallbackContract.test_empty_and_whitespace_inputs_return_zeros) ... ok
test_nonstring_input_is_rejected_without_calling_service (test_example.TestUiCallbackContract.test_nonstring_input_is_rejected_without_calling_service) ... ok
test_normal_input_returns_expected_counts (test_example.TestUiCallbackContract.test_normal_input_returns_expected_counts) ... ok

----------------------------------------------------------------------
Ran 5 tests in 0.085s

OK
```

## 4. Deliberate Wrong-Result Failure Check

Command (monkeypatches `run_text_analysis_callback` in memory for a single fresh-process run without editing source files):

```bash
python3 -c 'import sys, unittest; sys.path.insert(0, "chapters/en/chapter9/applied-labs/r16-t005"); import test_example; test_example.run_text_analysis_callback = lambda text, service=None: {"word_count": 999, "unique_count": 999}; res = unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.loadTestsFromModule(test_example)); sys.exit(0 if res.wasSuccessful() else 1)'
```

- **Expected:** Assertions fail and the test runner exits non-zero (`1`).
- **Actual output (exit code 1):**

```text
Ran 5 tests in 0.089s

FAILED (failures=8)
```
