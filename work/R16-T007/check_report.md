# R16-T007 Verification Evidence

- **Branch:** `R16-T007`
- **Tool Version:** `Python 3.15.2`

## 1. CLI Worked-Example Run (Normal, Empty, and Non-String Scenarios)

Command:

```bash
python3 chapters/en/chapter9/applied-labs/r16-t007/example.py
```

- **Inputs (simulated local callback):**
  1. `normal`: `"red red apple"`
  2. `empty`: `""`
  3. `nonstring`: `123`
- **Expected output:**
  - `normal` → `tokens=['red', 'red', 'apple'] -> word_count=3, unique_count=2`
  - `empty` → `tokens=[] -> word_count=0, unique_count=0`
  - `nonstring` → `rejected (Expected str input, got int.)`
- **Actual output (exit code 0):**

```text
normal (simulated local callback): input='red red apple' -> tokens=['red', 'red', 'apple'] -> word_count=3, unique_count=2
empty (simulated local callback): input='' -> tokens=[] -> word_count=0, unique_count=0
nonstring (simulated local callback): input=123 -> rejected (Expected str input, got int.)
```

## 2. Individual Fresh-Process & Invalid-Flag Runs

Commands:

```bash
python3 chapters/en/chapter9/applied-labs/r16-t007/example.py --scenario normal
python3 chapters/en/chapter9/applied-labs/r16-t007/example.py --scenario empty
python3 chapters/en/chapter9/applied-labs/r16-t007/example.py --scenario nonstring
python3 chapters/en/chapter9/applied-labs/r16-t007/example.py --scenario invalid
```

- **Actual output (valid scenario runs, exit code 0):**

```text
normal (simulated local callback): input='red red apple' -> tokens=['red', 'red', 'apple'] -> word_count=3, unique_count=2
empty (simulated local callback): input='' -> tokens=[] -> word_count=0, unique_count=0
nonstring (simulated local callback): input=123 -> rejected (Expected str input, got int.)
```

- **Actual output (`--scenario invalid`, exit code 2):**

```text
usage: example.py [-h] [--scenario {all,normal,empty,nonstring}]
example.py: error: argument --scenario: invalid choice: 'invalid' (choose from 'all', 'normal', 'empty', 'nonstring')
```

## 3. Regression Unit Test Suite

Command:

```bash
python3 -m unittest discover -s chapters/en/chapter9/applied-labs/r16-t007 -p "test_*.py" -v
```

- **Expected:** All 4 tests pass (`Ran 4 tests`) and exit `0`.
- **Actual output (exit code 0):**

```text
test_cli_fresh_process_matches_published_worked_examples (test_example.TestInterfaceCallbackWorkedExample.test_cli_fresh_process_matches_published_worked_examples) ... ok
test_output_schema_validator_rejects_invalid_shapes (test_example.TestInterfaceCallbackWorkedExample.test_output_schema_validator_rejects_invalid_shapes) ... ok
test_published_worked_examples_regression (test_example.TestInterfaceCallbackWorkedExample.test_published_worked_examples_regression) ... ok
test_whitespace_boundary_and_nonstring_variants (test_example.TestInterfaceCallbackWorkedExample.test_whitespace_boundary_and_nonstring_variants) ... ok

----------------------------------------------------------------------
Ran 4 tests in 0.088s

OK
```

## 4. Deliberate Wrong-Result Failure Check

Command (monkeypatches `analyze_text` in memory for a single fresh-process run without editing source files):

```bash
python3 -c 'import sys, unittest; sys.path.insert(0, "chapters/en/chapter9/applied-labs/r16-t007"); import test_example; test_example.analyze_text = lambda _t: {"word_count": 999, "unique_count": 999}; res = unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.loadTestsFromModule(test_example)); sys.exit(0 if res.wasSuccessful() else 1)'
```

- **Expected:** Regression tests fail and exit non-zero (`1`).
- **Actual output (exit code 1):**

```text
Ran 4 tests in 0.092s

FAILED (failures=4)
```
