"""Deterministic local whitespace-token preflight fixture for Chapter 1 Section 2.

Note: `str.split()` is a teaching approximation only, not a model's real tokenizer.
"""

import argparse

TOKENIZER_LABEL = "whitespace_teaching_approximation"

EXPECTED_FIXTURES = (
    {
        "name": "over_budget",
        "prompt": "one two three four",
        "budget": 3,
        "retained_tokens": ["one", "two", "three"],
        "removed_count": 1,
        "truncated": True,
    },
    {
        "name": "exact_budget",
        "prompt": "one two three",
        "budget": 3,
        "retained_tokens": ["one", "two", "three"],
        "removed_count": 0,
        "truncated": False,
    },
    {
        "name": "empty_input",
        "prompt": "",
        "budget": 3,
        "retained_tokens": [],
        "removed_count": 0,
        "truncated": False,
    },
    {
        "name": "zero_budget",
        "prompt": "one two",
        "budget": 0,
        "retained_tokens": [],
        "removed_count": 2,
        "truncated": True,
    },
)


def tokenize_approx(prompt):
    """Split text on whitespace as a teaching approximation (not a real tokenizer)."""
    return prompt.split()


def preflight_token_budget(prompt, budget):
    """Direct preflight check partitioning retained and truncated tokens."""
    if budget < 0:
        raise ValueError("budget must be non-negative.")

    tokens = tokenize_approx(prompt)
    retained = []
    removed = []
    for index, token in enumerate(tokens):
        if index < budget:
            retained.append(token)
        else:
            removed.append(token)

    return {
        "tokenizer": TOKENIZER_LABEL,
        "budget": budget,
        "total_tokens": len(tokens),
        "retained_tokens": retained,
        "retained_count": len(retained),
        "removed_count": len(removed),
        "truncated": len(removed) > 0,
    }


def independent_budget_check(prompt, budget):
    """Simpler independent calculation using min/max arithmetic and list slicing."""
    if budget < 0:
        raise ValueError("budget must be non-negative.")

    tokens = tokenize_approx(prompt)
    total = len(tokens)
    retained_count = min(total, budget)
    removed_count = max(0, total - budget)
    return {
        "retained_tokens": tokens[:budget],
        "retained_count": retained_count,
        "removed_count": removed_count,
        "truncated": total > budget,
    }


def compare_approaches(prompt, budget):
    """Run both approaches on identical inputs and report whether they agree."""
    direct = preflight_token_budget(prompt, budget)
    simple = independent_budget_check(prompt, budget)
    matches = (
        direct["retained_tokens"] == simple["retained_tokens"]
        and direct["retained_count"] == simple["retained_count"]
        and direct["removed_count"] == simple["removed_count"]
        and direct["truncated"] == simple["truncated"]
    )
    return {"direct": direct, "independent": simple, "matches": matches}


def main(argv=None):
    """Run fixture comparisons or evaluate a single custom prompt/budget pair."""
    parser = argparse.ArgumentParser(
        description="Whitespace-token preflight check (teaching approximation)."
    )
    parser.add_argument("--prompt", help="Optional prompt string to evaluate.")
    parser.add_argument("--budget", type=int, help="Non-negative token budget.")
    args = parser.parse_args(argv)

    if (args.prompt is None) != (args.budget is None):
        parser.error("Provide both --prompt and --budget together, or neither.")

    if args.prompt is not None:
        comp = compare_approaches(args.prompt, args.budget)
        direct = comp["direct"]
        print(
            f"custom ({direct['tokenizer']}): budget={direct['budget']}, "
            f"retained={direct['retained_tokens']}, "
            f"removed_count={direct['removed_count']}, "
            f"truncated={direct['truncated']}, match={comp['matches']}"
        )
        return

    for row in EXPECTED_FIXTURES:
        comp = compare_approaches(row["prompt"], row["budget"])
        direct = comp["direct"]
        print(
            f"{row['name']} ({direct['tokenizer']}): budget={direct['budget']}, "
            f"retained={direct['retained_tokens']}, "
            f"removed_count={direct['removed_count']}, "
            f"truncated={direct['truncated']}, match={comp['matches']}"
        )


if __name__ == "__main__":
    main()
