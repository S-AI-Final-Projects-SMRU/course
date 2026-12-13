"""Pure UI callback contract and worked input-to-output example for Chapter 9.3.

Demonstrates `Interface(fn, inputs, outputs)` input/output validation locally
without launching Gradio or downloading ML models.
"""

import argparse

INTERFACE_CONTRACT = {
    "fn": "analyze_text",
    "inputs": ["text (str)"],
    "outputs": ["word_count (int >= 0)", "unique_count (int >= 0, <= word_count)"],
}

WORKED_EXAMPLES = (
    {
        "scenario": "normal",
        "input": "red red apple",
        "tokens": ["red", "red", "apple"],
        "unique_tokens": ["apple", "red"],
        "expected_output": {"word_count": 3, "unique_count": 2},
        "explanation": (
            "Validates str input, splits on whitespace into 3 tokens "
            "['red', 'red', 'apple'], and counts 2 distinct tokens {'apple', 'red'}."
        ),
    },
    {
        "scenario": "empty",
        "input": "",
        "tokens": [],
        "unique_tokens": [],
        "expected_output": {"word_count": 0, "unique_count": 0},
        "explanation": (
            "Validates empty str input, produces 0 tokens [], and returns zero counts."
        ),
    },
    {
        "scenario": "nonstring",
        "input": 123,
        "expected_error": TypeError,
        "expected_message": "Expected str input, got int.",
        "explanation": (
            "Rejects non-string input (int) at input validation before tokenization."
        ),
    },
)


def validate_text_input(text):
    """Validate input component contract (must be a Python str)."""
    if not isinstance(text, str):
        raise TypeError(f"Expected str input, got {type(text).__name__}.")


def validate_output_schema(output):
    """Validate callback output shape independently of Gradio UI components."""
    if not isinstance(output, dict):
        raise TypeError(f"Expected dict output, got {type(output).__name__}.")

    for key in ("word_count", "unique_count"):
        if key not in output:
            raise ValueError(f"Missing required output field: {key}")
        value = output[key]
        if not isinstance(value, int) or isinstance(value, bool):
            raise TypeError(f"Field '{key}' must be an int, got {type(value).__name__}.")
        if value < 0:
            raise ValueError(f"Field '{key}' must be non-negative, got {value}.")

    if output["unique_count"] > output["word_count"]:
        raise ValueError(
            f"unique_count ({output['unique_count']}) cannot exceed word_count ({output['word_count']})."
        )


def analyze_text(text):
    """Pure text-analysis callback returning validated word and unique counts."""
    validate_text_input(text)
    tokens = text.split()
    output = {
        "word_count": len(tokens),
        "unique_count": len(set(tokens)),
    }
    validate_output_schema(output)
    return output


def analyze_text_worked(text):
    """Return input-to-output trace steps alongside the validated callback output."""
    validate_text_input(text)
    tokens = text.split()
    unique_tokens = sorted(set(tokens))
    output = analyze_text(text)
    return {
        "input": text,
        "tokens": tokens,
        "unique_tokens": unique_tokens,
        "output": output,
    }


def check_worked_examples(cases=WORKED_EXAMPLES, callback=analyze_text):
    """Verify each worked example against its expected output or expected error."""
    for case in cases:
        if "expected_error" in case:
            try:
                result = callback(case["input"])
            except Exception as exc:
                if not isinstance(exc, case["expected_error"]):
                    raise AssertionError(
                        f"Scenario '{case['scenario']}': expected {case['expected_error'].__name__}, "
                        f"got {type(exc).__name__}."
                    ) from exc
                if str(exc) != case["expected_message"]:
                    raise AssertionError(
                        f"Scenario '{case['scenario']}': expected message {case['expected_message']!r}, "
                        f"got {str(exc)!r}."
                    ) from exc
            else:
                raise AssertionError(
                    f"Scenario '{case['scenario']}': expected {case['expected_error'].__name__}, "
                    f"got {result!r}."
                )
        else:
            actual = callback(case["input"])
            if actual != case["expected_output"]:
                raise AssertionError(
                    f"Scenario '{case['scenario']}': expected {case['expected_output']!r}, "
                    f"got {actual!r}."
                )


def main(argv=None):
    """Execute the published worked examples from the CLI (simulated local callback)."""
    parser = argparse.ArgumentParser(
        description="Offline UI callback contract and worked examples for Chapter 9.3."
    )
    parser.add_argument(
        "--scenario",
        choices=["all", "normal", "empty", "nonstring"],
        default="all",
        help="Run all worked examples or one specific scenario.",
    )
    args = parser.parse_args(argv)

    selected = (
        WORKED_EXAMPLES
        if args.scenario == "all"
        else tuple(item for item in WORKED_EXAMPLES if item["scenario"] == args.scenario)
    )

    for item in selected:
        sample = item["input"]
        try:
            trace = analyze_text_worked(sample)
            out = trace["output"]
            print(
                f"{item['scenario']} (simulated local callback): input={sample!r} -> "
                f"tokens={trace['tokens']} -> word_count={out['word_count']}, "
                f"unique_count={out['unique_count']}"
            )
        except TypeError as exc:
            print(
                f"{item['scenario']} (simulated local callback): input={sample!r} -> "
                f"rejected ({exc})"
            )


if __name__ == "__main__":
    main()
