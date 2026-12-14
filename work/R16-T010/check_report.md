# R16-T010 Verification Evidence

- **Branch:** `R16-T010`
- **Tool Version:** `Python 3.15.2`

## 1. CLI Fixture & Applied-Question Run

Command:

```bash
python3 chapters/en/chapter8/applied-labs/r16-t010/example.py
```

- **Inputs (whitespace teaching approximation — not a model's real tokenizer):**
  1. `over_budget`: `prompt="one two three four"`, `budget=3`
  2. `empty_input`: `prompt=""`, `budget=3`
  3. `negative_budget`: `prompt="one two"`, `budget=-1`
  4. Applied questions: `predict_output`, `diagnose_failure`, `boundary_policy`
- **Expected output:**
  - `over_budget` → `retained=['one', 'two', 'three'], removed_count=1, truncated=True`
  - `empty_input` → `retained=[], removed_count=0, truncated=False`
  - `negative_budget` → `rejected (budget must be non-negative, got -1.)`
  - All three applied questions → `verified=True`
- **Actual output (exit code 0):**

```text
over_budget (whitespace_teaching_approximation_not_real_tokenizer): retained=['one', 'two', 'three'], removed_count=1, truncated=True
empty_input (whitespace_teaching_approximation_not_real_tokenizer): retained=[], removed_count=0, truncated=False
negative_budget (whitespace_teaching_approximation_not_real_tokenizer): rejected (budget must be non-negative, got -1.)
question predict_output [predict an output]: verified=True -> retained_tokens=['one', 'two', 'three'], removed_count=1, truncated=True
question diagnose_failure [diagnose a failure]: verified=True -> Raises ValueError because negative budgets are invalid preflight inputs.
question boundary_policy [choose a boundary policy]: verified=True -> Truncate only when len(tokens) > budget (strictly greater than).
```

## 2. Individual Fresh-Process & Invalid-Flag Runs

Commands:

```bash
python3 chapters/en/chapter8/applied-labs/r16-t010/example.py --scenario over_budget
python3 chapters/en/chapter8/applied-labs/r16-t010/example.py --scenario empty_input
python3 chapters/en/chapter8/applied-labs/r16-t010/example.py --scenario negative_budget
python3 chapters/en/chapter8/applied-labs/r16-t010/example.py --scenario invalid
```

- **Actual output (valid scenario runs, exit code 0):**

```text
over_budget (whitespace_teaching_approximation_not_real_tokenizer): retained=['one', 'two', 'three'], removed_count=1, truncated=True
empty_input (whitespace_teaching_approximation_not_real_tokenizer): retained=[], removed_count=0, truncated=False
negative_budget (whitespace_teaching_approximation_not_real_tokenizer): rejected (budget must be non-negative, got -1.)
```

- **Actual output (`--scenario invalid`, exit code 2):**

```text
usage: example.py [-h]
                  [--scenario {all,over_budget,empty_input,negative_budget}]
example.py: error: argument --scenario: invalid choice: 'invalid' (choose from 'all', 'over_budget', 'empty_input', 'negative_budget')
```

## 3. Unit Test Suite

Command:

```bash
python3 -m unittest discover -s chapters/en/chapter8/applied-labs/r16-t010 -p "test_*.py" -v
```

- **Expected:** All 5 tests pass (`Ran 5 tests`) and exit `0`.
- **Actual output (exit code 0):**

```text
test_budget_three_truncates_four_word_prompt (test_example.TestTokenBudgetPreflightAssessment.test_budget_three_truncates_four_word_prompt) ... ok
test_cli_fresh_process_scenarios_and_questions (test_example.TestTokenBudgetPreflightAssessment.test_cli_fresh_process_scenarios_and_questions) ... ok
test_empty_input_and_exact_budget_retain_without_truncation (test_example.TestTokenBudgetPreflightAssessment.test_empty_input_and_exact_budget_retain_without_truncation) ... ok
test_negative_budget_and_invalid_types_are_rejected (test_example.TestTokenBudgetPreflightAssessment.test_negative_budget_and_invalid_types_are_rejected) ... ok
test_three_applied_questions_have_rationales_and_executable_checks (test_example.TestTokenBudgetPreflightAssessment.test_three_applied_questions_have_rationales_and_executable_checks) ... ok

----------------------------------------------------------------------
Ran 5 tests in 0.085s

OK
```

## 4. Deliberate Wrong-Result Failure Check

Command (monkeypatches `example.preflight_token_budget` and `test_example.preflight_token_budget` in memory for a single fresh-process run without editing source files):

```bash
python3 -c 'import sys, unittest; sys.path.insert(0, "chapters/en/chapter8/applied-labs/r16-t010"); import example, test_example; bad = lambda p, b: {"tokenizer": example.TOKENIZER_LABEL, "budget": b, "total_tokens": 0, "retained_tokens": [], "removed_count": 0, "truncated": False}; example.preflight_token_budget = bad; test_example.preflight_token_budget = bad; res = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromModule(test_example)); sys.exit(0 if res.wasSuccessful() else 1)'
```

- **Expected:** All 4 in-memory unit tests fail and exit non-zero (`1`), while the fresh-process CLI subprocess test passes.
- **Actual output (exit code 1):**

```text
test_budget_three_truncates_four_word_prompt (test_example.TestTokenBudgetPreflightAssessment.test_budget_three_truncates_four_word_prompt) ... FAIL
test_cli_fresh_process_scenarios_and_questions (test_example.TestTokenBudgetPreflightAssessment.test_cli_fresh_process_scenarios_and_questions) ... ok
test_empty_input_and_exact_budget_retain_without_truncation (test_example.TestTokenBudgetPreflightAssessment.test_empty_input_and_exact_budget_retain_without_truncation) ... FAIL
test_negative_budget_and_invalid_types_are_rejected (test_example.TestTokenBudgetPreflightAssessment.test_negative_budget_and_invalid_types_are_rejected) ... FAIL
test_three_applied_questions_have_rationales_and_executable_checks (test_example.TestTokenBudgetPreflightAssessment.test_three_applied_questions_have_rationales_and_executable_checks) ... FAIL

======================================================================
FAIL: test_budget_three_truncates_four_word_prompt (test_example.TestTokenBudgetPreflightAssessment.test_budget_three_truncates_four_word_prompt)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/Users/slime/explore/S&AI_Final_Project/chapters/en/chapter8/applied-labs/r16-t010/test_example.py", line 23, in test_budget_three_truncates_four_word_prompt
    self.assertEqual(res["total_tokens"], 4)
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: 0 != 4

======================================================================
FAIL: test_empty_input_and_exact_budget_retain_without_truncation (test_example.TestTokenBudgetPreflightAssessment.test_empty_input_and_exact_budget_retain_without_truncation)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/Users/slime/explore/S&AI_Final_Project/chapters/en/chapter8/applied-labs/r16-t010/test_example.py", line 35, in test_empty_input_and_exact_budget_retain_without_truncation
    self.assertEqual(exact["retained_tokens"], ["one", "two"])
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: Lists differ: [] != ['one', 'two']
...
======================================================================
FAIL: test_negative_budget_and_invalid_types_are_rejected (test_example.TestTokenBudgetPreflightAssessment.test_negative_budget_and_invalid_types_are_rejected)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/Users/slime/explore/S&AI_Final_Project/chapters/en/chapter8/applied-labs/r16-t010/test_example.py", line 40, in test_negative_budget_and_invalid_types_are_rejected
    with self.assertRaisesRegex(ValueError, "non-negative"):
         ~~~~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: ValueError not raised

======================================================================
FAIL: test_three_applied_questions_have_rationales_and_executable_checks (test_example.TestTokenBudgetPreflightAssessment.test_three_applied_questions_have_rationales_and_executable_checks)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/Users/slime/explore/S&AI_Final_Project/chapters/en/chapter8/applied-labs/r16-t010/test_example.py", line 56, in test_three_applied_questions_have_rationales_and_executable_checks
    outcomes = verify_applied_questions()
  File "/Users/slime/explore/S&AI_Final_Project/chapters/en/chapter8/applied-labs/r16-t010/example.py", line 108, in verify_applied_questions
    evidence = item["check"]()
  File "/Users/slime/explore/S&AI_Final_Project/chapters/en/chapter8/applied-labs/r16-t010/example.py", line 41, in _check_predict_output
    raise AssertionError(f"Unexpected preflight result: {res}")
AssertionError: Unexpected preflight result: {'tokenizer': 'whitespace_teaching_approximation_not_real_tokenizer', 'budget': 3, 'total_tokens': 0, 'retained_tokens': [], 'removed_count': 0, 'truncated': False}

----------------------------------------------------------------------
Ran 5 tests in 0.087s

FAILED (failures=4)
```
