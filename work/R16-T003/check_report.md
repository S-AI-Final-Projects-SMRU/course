# R16-T003 Verification Evidence

- **Branch:** `R16-T003`
- **Tool Version:** `Python 3.15.2`

## 1. CLI Fixture Comparison Run

Command:

```bash
python3 chapters/en/chapter1/applied-labs/r16-t003/example.py
```

- **Inputs (identical across direct implementation, independent `min`/`max`/slice calculation, and `EXPECTED_FIXTURES`):**
  1. `over_budget`: `prompt="one two three four"`, `budget=3`
  2. `exact_budget`: `prompt="one two three"`, `budget=3`
  3. `empty_input`: `prompt=""`, `budget=3`
  4. `zero_budget`: `prompt="one two"`, `budget=0`
- **Expected output:**
  - `over_budget` retains `['one', 'two', 'three']`, `removed_count=1`, `truncated=True`, `match=True`
  - `exact_budget` retains `['one', 'two', 'three']`, `removed_count=0`, `truncated=False`, `match=True`
  - `empty_input` retains `[]`, `removed_count=0`, `truncated=False`, `match=True`
  - `zero_budget` retains `[]`, `removed_count=2`, `truncated=True`, `match=True`
- **Actual output (exit code 0):**

```text
over_budget (whitespace_teaching_approximation): budget=3, retained=['one', 'two', 'three'], removed_count=1, truncated=True, match=True
exact_budget (whitespace_teaching_approximation): budget=3, retained=['one', 'two', 'three'], removed_count=0, truncated=False, match=True
empty_input (whitespace_teaching_approximation): budget=3, retained=[], removed_count=0, truncated=False, match=True
zero_budget (whitespace_teaching_approximation): budget=0, retained=[], removed_count=2, truncated=True, match=True
```

## 2. Custom CLI Normal, Empty, and Negative-Budget Failure Runs

Commands:

```bash
python3 chapters/en/chapter1/applied-labs/r16-t003/example.py --prompt "one two three four" --budget 3
python3 chapters/en/chapter1/applied-labs/r16-t003/example.py --prompt "" --budget 3
python3 chapters/en/chapter1/applied-labs/r16-t003/example.py --prompt "one two" --budget -1
```

- **Actual output (custom normal and empty cases, exit code 0):**

```text
custom (whitespace_teaching_approximation): budget=3, retained=['one', 'two', 'three'], removed_count=1, truncated=True, match=True
custom (whitespace_teaching_approximation): budget=3, retained=[], removed_count=0, truncated=False, match=True
```

- **Actual output (negative budget, exit code 1):**

```text
Traceback (most recent call last):
  File "/Users/slime/explore/S&AI_Final_Project/chapters/en/chapter1/applied-labs/r16-t003/example.py", line 141, in <module>
    main()
    ~~~~^^
  File "/Users/slime/explore/S&AI_Final_Project/chapters/en/chapter1/applied-labs/r16-t003/example.py", line 119, in main
    comp = compare_approaches(args.prompt, args.budget)
  File "/Users/slime/explore/S&AI_Final_Project/chapters/en/chapter1/applied-labs/r16-t003/example.py", line 95, in compare_approaches
    direct = preflight_token_budget(prompt, budget)
  File "/Users/slime/explore/S&AI_Final_Project/chapters/en/chapter1/applied-labs/r16-t003/example.py", line 54, in preflight_token_budget
    raise ValueError("budget must be non-negative.")
ValueError: budget must be non-negative.
```

## 3. Unit Test Suite

Command:

```bash
python3 -m unittest discover -s chapters/en/chapter1/applied-labs/r16-t003 -p "test_*.py" -v
```

- **Expected:** All 7 tests pass (over-budget, empty/whitespace input, negative-budget rejection, exact & zero-budget boundaries, two-approach & table agreement, teaching-approximation label, and fresh-process CLI checks) and exit `0`.
- **Actual output (exit code 0):**

```text
test_cli_fresh_process_scenarios (test_example.TestTokenBudgetPreflight.test_cli_fresh_process_scenarios) ... ok
test_empty_and_whitespace_input_retains_none (test_example.TestTokenBudgetPreflight.test_empty_and_whitespace_input_retains_none) ... ok
test_exact_and_zero_budget_boundaries (test_example.TestTokenBudgetPreflight.test_exact_and_zero_budget_boundaries) ... ok
test_negative_budget_is_rejected (test_example.TestTokenBudgetPreflight.test_negative_budget_is_rejected) ... ok
test_over_budget_retains_three_and_reports_one_removed (test_example.TestTokenBudgetPreflight.test_over_budget_retains_three_and_reports_one_removed) ... ok
test_tokenizer_labeled_as_teaching_approximation (test_example.TestTokenBudgetPreflight.test_tokenizer_labeled_as_teaching_approximation) ... ok
test_two_approaches_and_expected_table_agree_on_identical_inputs (test_example.TestTokenBudgetPreflight.test_two_approaches_and_expected_table_agree_on_identical_inputs) ... ok

----------------------------------------------------------------------
Ran 7 tests in 0.131s

OK
```

## 4. Deliberate Wrong-Result Failure Check

Command (monkeypatches `preflight_token_budget` in memory for a single fresh-process run without editing source files):

```bash
python3 -c '
import sys, unittest
sys.path.insert(0, "chapters/en/chapter1/applied-labs/r16-t003")
import test_example
orig = test_example.preflight_token_budget
test_example.preflight_token_budget = lambda prompt, budget: {**orig(prompt, budget), "removed_count": 0, "truncated": False}
res = unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.loadTestsFromModule(test_example))
sys.exit(0 if res.wasSuccessful() else 1)
'
```

- **Expected:** Suite fails and exits non-zero when `removed_count` and `truncated` are forced wrong.
- **Actual output (exit code 1):**

```text
..F.F.F
======================================================================
FAIL: test_exact_and_zero_budget_boundaries (test_example.TestTokenBudgetPreflight.test_exact_and_zero_budget_boundaries)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/Users/slime/explore/S&AI_Final_Project/chapters/en/chapter1/applied-labs/r16-t003/test_example.py", line 50, in test_exact_and_zero_budget_boundaries
    self.assertEqual(zero["removed_count"], 2)
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: 0 != 2

======================================================================
FAIL: test_over_budget_retains_three_and_reports_one_removed (test_example.TestTokenBudgetPreflight.test_over_budget_retains_three_and_reports_one_removed)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/Users/slime/explore/S&AI_Final_Project/chapters/en/chapter1/applied-labs/r16-t003/test_example.py", line 25, in test_over_budget_retains_three_and_reports_one_removed
    self.assertEqual(result["removed_count"], 1)
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: 0 != 1

======================================================================
FAIL: test_two_approaches_and_expected_table_agree_on_identical_inputs (test_example.TestTokenBudgetPreflight.test_two_approaches_and_expected_table_agree_on_identical_inputs)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/Users/slime/explore/S&AI_Final_Project/chapters/en/chapter1/applied-labs/r16-t003/test_example.py", line 61, in test_two_approaches_and_expected_table_agree_on_identical_inputs
    self.assertEqual(direct["removed_count"], row["removed_count"])
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: 0 != 1

----------------------------------------------------------------------
Ran 7 tests in 0.138s

FAILED (failures=3)
```
