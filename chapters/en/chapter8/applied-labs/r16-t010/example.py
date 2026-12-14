"""Deterministic local whitespace-token preflight and scenario assessment for Chapter 8.2.

Note: `str.split()` is a teaching approximation only, NOT a model's real tokenizer.
"""

import argparse

TOKENIZER_LABEL = "whitespace_teaching_approximation_not_real_tokenizer"


def tokenize_approx(prompt):
    """Teaching approximation splitting text on whitespace (not a real model tokenizer)."""
    if not isinstance(prompt, str):
        raise TypeError(f"prompt must be a str, got {type(prompt).__name__}.")
    return prompt.split()


def preflight_token_budget(prompt, budget):
    """Check prompt token length against budget; report retained tokens and truncation."""
    if isinstance(budget, bool) or not isinstance(budget, int):
        raise TypeError(f"budget must be an int, got {type(budget).__name__}.")
    if budget < 0:
        raise ValueError(f"budget must be non-negative, got {budget}.")

    tokens = tokenize_approx(prompt)
    retained = tokens[:budget]
    removed = tokens[budget:]
    return {
        "tokenizer": TOKENIZER_LABEL,
        "budget": budget,
        "total_tokens": len(tokens),
        "retained_tokens": retained,
        "removed_count": len(removed),
        "truncated": len(removed) > 0,
    }


def _check_predict_output():
    res = preflight_token_budget("one two three four", 3)
    if res["retained_tokens"] != ["one", "two", "three"] or res["removed_count"] != 1 or not res["truncated"]:
        raise AssertionError(f"Unexpected preflight result: {res}")
    return res


def _check_diagnose_failure():
    try:
        preflight_token_budget("one two", -1)
    except ValueError as exc:
        if "non-negative" not in str(exc):
            raise AssertionError(f"Unexpected ValueError message: {exc}") from exc
        return {"rejected_with": "ValueError", "message": str(exc)}
    raise AssertionError("Negative budget -1 was not rejected.")


def _check_boundary_policy():
    empty_res = preflight_token_budget("", 0)
    exact_res = preflight_token_budget("one two", 2)
    if empty_res["retained_tokens"] != [] or empty_res["removed_count"] != 0 or empty_res["truncated"]:
        raise AssertionError(f"Empty boundary failed: {empty_res}")
    if exact_res["retained_tokens"] != ["one", "two"] or exact_res["removed_count"] != 0 or exact_res["truncated"]:
        raise AssertionError(f"Exact-budget boundary failed: {exact_res}")
    return {"empty": empty_res, "exact": exact_res}


def get_applied_questions():
    """Return three applied scenario questions with rationales and executable checks."""
    return (
        {
            "question_id": "predict_output",
            "category": "predict an output",
            "question": "What does budget=3 with 'one two three four' retain and remove?",
            "answer": "retained_tokens=['one', 'two', 'three'], removed_count=1, truncated=True",
            "rationale": (
                "Whitespace splitting produces 4 tokens; slicing [:3] retains the first 3 "
                "and drops 1 trailing token ('four'), setting truncated=True."
            ),
            "check": _check_predict_output,
        },
        {
            "question_id": "diagnose_failure",
            "category": "diagnose a failure",
            "question": "Why does preflight_token_budget('one two', -1) fail instead of truncating?",
            "answer": "Raises ValueError because negative budgets are invalid preflight inputs.",
            "rationale": (
                "Like Chapter 8.2 input checks before model execution, budget < 0 cannot "
                "represent a valid token limit and is rejected up front."
            ),
            "check": _check_diagnose_failure,
        },
        {
            "question_id": "boundary_policy",
            "category": "choose a boundary policy",
            "question": "Which truncation policy avoids false truncation at empty or exact budget?",
            "answer": "Truncate only when len(tokens) > budget (strictly greater than).",
            "rationale": (
                "Strict len(tokens) > budget ensures empty input ('', budget=0) and exact fits "
                "('one two', budget=2) report removed_count=0 and truncated=False."
            ),
            "check": _check_boundary_policy,
        },
    )


def verify_applied_questions():
    """Execute the factual check for each applied question."""
    outcomes = []
    for item in get_applied_questions():
        evidence = item["check"]()
        outcomes.append(
            {
                "question_id": item["question_id"],
                "category": item["category"],
                "answer": item["answer"],
                "rationale": item["rationale"],
                "evidence": evidence,
            }
        )
    return outcomes


def get_scenarios():
    """Return normal, empty-boundary, and negative-budget failure fixtures."""
    return (
        {"scenario": "over_budget", "prompt": "one two three four", "budget": 3},
        {"scenario": "empty_input", "prompt": "", "budget": 3},
        {"scenario": "negative_budget", "prompt": "one two", "budget": -1},
    )


def main(argv=None):
    """Run local preflight fixtures and applied-question executable checks."""
    parser = argparse.ArgumentParser(
        description="Chapter 8.2 whitespace token-budget preflight & scenario assessment."
    )
    parser.add_argument(
        "--scenario",
        choices=["all", "over_budget", "empty_input", "negative_budget"],
        default="all",
        help="Run all scenarios + applied checks, or one specific fixture.",
    )
    args = parser.parse_args(argv)

    all_scenarios = get_scenarios()
    selected = (
        all_scenarios
        if args.scenario == "all"
        else tuple(s for s in all_scenarios if s["scenario"] == args.scenario)
    )

    for item in selected:
        try:
            res = preflight_token_budget(item["prompt"], item["budget"])
            print(
                f"{item['scenario']} ({TOKENIZER_LABEL}): retained={res['retained_tokens']}, "
                f"removed_count={res['removed_count']}, truncated={res['truncated']}"
            )
        except ValueError as exc:
            print(f"{item['scenario']} ({TOKENIZER_LABEL}): rejected ({exc})")

    if args.scenario == "all":
        for qa in verify_applied_questions():
            print(f"question {qa['question_id']} [{qa['category']}]: verified=True -> {qa['answer']}")


if __name__ == "__main__":
    main()
