"""Minimal reproducible-error fixture illustrating the Chapter 8 forum bug-report lesson.

Simulates DistilBERT's 512-token position-embedding boundary using Python stdlib only.
"""

import argparse
import platform
import traceback

MAX_SEQ_LENGTH = 512


def simulate_forward_pass(tokens, max_length=MAX_SEQ_LENGTH):
    """Simulate a model forward pass that enforces a maximum token sequence length.

    Boundary decision:
        Valid sequence lengths satisfy 1 <= len(tokens) <= max_length.
        Empty sequences raise ValueError; sequences with len(tokens) > max_length
        deterministically raise IndexError (matching the lesson's 512-token limit).
    """
    if max_length < 1:
        raise ValueError("max_length must be at least 1.")
    if len(tokens) < 1:
        raise ValueError("tokens must contain at least 1 item.")
    if len(tokens) > max_length:
        raise IndexError(
            "index out of range in self: "
            f"sequence length {len(tokens)} exceeds max_length {max_length}"
        )
    return {
        "status": "ok",
        "token_count": len(tokens),
        "max_length": max_length,
        "simulated": True,
    }


def build_error_report(tokens, max_length=MAX_SEQ_LENGTH, command=None):
    """Run simulate_forward_pass and return a secret-free 5-field diagnostic report."""
    exact_command = command or (
        "python3 chapters/en/chapter8/applied-labs/r16-t002/example.py --case invalid"
    )
    environment = (
        f"Python {platform.python_version()} "
        f"({platform.system()} {platform.machine()}), "
        "local-simulated-model (no external API or secrets)"
    )
    expected_result = (
        f"Forward pass succeeds when 1 <= token_count <= {max_length} "
        "(simulated DistilBERT max_length)."
    )
    try:
        result = simulate_forward_pass(tokens, max_length=max_length)
        actual_result = (
            f"Succeeded with status={result['status']}, "
            f"token_count={result['token_count']}."
        )
        tb_text = "None (no exception raised)"
        succeeded = True
    except IndexError as exc:
        actual_result = f"Raised IndexError: {exc}"
        tb_text = traceback.format_exc().strip()
        succeeded = False

    return {
        "succeeded": succeeded,
        "environment": environment,
        "exact_command": exact_command,
        "expected_result": expected_result,
        "actual_result": actual_result,
        "traceback": tb_text,
    }


def get_boundary_fixtures():
    """Return the smallest valid (1), boundary (512), and smallest invalid (513) fixtures."""
    return {
        "valid": ["tok"],
        "boundary": ["tok"] * MAX_SEQ_LENGTH,
        "invalid": ["tok"] * (MAX_SEQ_LENGTH + 1),
    }


def main(argv=None):
    """Run boundary fixtures or a single case in a fresh process."""
    parser = argparse.ArgumentParser(
        description="Reproducible-error boundary fixture (simulated DistilBERT max_length=512)."
    )
    parser.add_argument(
        "--case",
        choices=["report", "valid", "boundary", "invalid"],
        default="report",
        help="Run all fixtures and print the 5-field report, or run one specific case.",
    )
    args = parser.parse_args(argv)
    fixtures = get_boundary_fixtures()

    if args.case in ("valid", "boundary", "invalid"):
        result = simulate_forward_pass(fixtures[args.case])
        print(
            f"{args.case} (simulated): status={result['status']}, "
            f"token_count={result['token_count']}, max_length={result['max_length']}"
        )
        return

    for name in ("valid", "boundary"):
        res = simulate_forward_pass(fixtures[name])
        print(
            f"{name} (simulated): status={res['status']}, "
            f"token_count={res['token_count']}, max_length={res['max_length']}"
        )

    report = build_error_report(fixtures["invalid"])
    print("invalid (simulated): token_count=513, max_length=512")
    print(f"environment: {report['environment']}")
    print(f"exact_command: {report['exact_command']}")
    print(f"expected_result: {report['expected_result']}")
    print(f"actual_result: {report['actual_result']}")
    print(f"traceback:\n{report['traceback']}")


if __name__ == "__main__":
    main()
