"""Pure UI callback contract and deterministic offline service adapter.

Illustrates Chapter 9's Gradio `Interface(fn, inputs, outputs)` callback
boundary without launching Gradio or calling a live model/Space.
"""

import argparse


def local_text_adapter(text):
    """Deterministic local adapter simulating an external text-analysis service."""
    words = text.split()
    return {
        "word_count": len(words),
        "unique_count": len(set(words)),
    }


def validate_text_input(text):
    """Reject non-string inputs before calling the underlying service."""
    if not isinstance(text, str):
        raise TypeError(f"Expected str input, got {type(text).__name__}.")


def validate_output_schema(output):
    """Validate the callback output dictionary independently of the UI framework."""
    if not isinstance(output, dict):
        raise TypeError(f"Expected dict output from service, got {type(output).__name__}.")

    for key in ("word_count", "unique_count"):
        if key not in output:
            raise ValueError(f"Missing required output key: {key}")
        value = output[key]
        if not isinstance(value, int) or isinstance(value, bool):
            raise TypeError(f"Field '{key}' must be an int, got {type(value).__name__}.")
        if value < 0:
            raise ValueError(f"Field '{key}' must be non-negative, got {value}.")

    if output["unique_count"] > output["word_count"]:
        raise ValueError(
            f"unique_count ({output['unique_count']}) cannot exceed word_count ({output['word_count']})."
        )


def run_text_analysis_callback(text, service=local_text_adapter):
    """Pure UI callback wrapping an injectable callable service adapter."""
    validate_text_input(text)
    if not callable(service):
        raise TypeError(f"Service adapter must be callable, got {type(service).__name__}.")

    result = service(text)
    validate_output_schema(result)
    return {
        "word_count": result["word_count"],
        "unique_count": result["unique_count"],
    }


def get_scenarios():
    """Return normal, boundary, and invalid-input fixtures."""
    return {
        "normal": "red red apple",
        "empty": "",
        "nonstring": 123,
    }


def main(argv=None):
    """Run local callback contract fixtures (simulated offline adapter)."""
    parser = argparse.ArgumentParser(
        description="Offline UI callback contract with deterministic local adapter."
    )
    parser.add_argument(
        "--scenario",
        choices=["all", "normal", "empty", "nonstring"],
        default="all",
        help="Run all scenarios or one specific fixture.",
    )
    args = parser.parse_args(argv)
    scenarios = get_scenarios()
    keys = list(scenarios.keys()) if args.scenario == "all" else [args.scenario]

    for key in keys:
        sample = scenarios[key]
        try:
            output = run_text_analysis_callback(sample)
            print(
                f"{key} (simulated local adapter): input={sample!r} -> "
                f"word_count={output['word_count']}, unique_count={output['unique_count']}"
            )
        except TypeError as exc:
            print(f"{key} (simulated local adapter): input={sample!r} -> rejected ({exc})")


if __name__ == "__main__":
    main()
