"""Minimal structural security-scenario rubric with step state trace and invariant.

Note: Automated checks verify structural completeness and keyword overlap only;
human review judges the security explanation itself.
"""

import argparse
import re

REQUIRED_FIELDS = ("asset", "threat", "control", "residual_risk")
STOPWORDS = {
    "about",
    "after",
    "before",
    "being",
    "between",
    "chapter",
    "could",
    "during",
    "enable",
    "from",
    "into",
    "other",
    "page",
    "should",
    "their",
    "there",
    "these",
    "this",
    "through",
    "under",
    "using",
    "with",
}


def get_scenarios():
    """Return three fictional Chapter 3 security scenarios (pass, fail, review)."""
    return {
        "complete_pass": {
            "scenario_id": "complete_pass",
            "asset": "Fine-tuned Chapter 3 model weights",
            "threat": "Tampered model weights published to the community hub",
            "control": "Verify SHA-256 checksums for model weights and signed release tags",
            "residual_risk": "Low: compromised maintainer signing keys remain possible.",
        },
        "missing_asset_fail": {
            "scenario_id": "missing_asset_fail",
            "asset": "",
            "threat": "Session token leak during certificate quiz submission",
            "control": "Rotate short-lived quiz session tokens with minimal scope",
            "residual_risk": "Medium: token interception before expiry remains possible.",
        },
        "unrelated_control_review": {
            "scenario_id": "unrelated_control_review",
            "asset": "Chapter 3 fine-tuning checkpoints",
            "threat": "Poisoned samples injected into the fine-tuning dataset",
            "control": "Apply dark theme colors to the certificate dashboard layout",
            "residual_risk": "High: dataset poisoning remains unmitigated.",
        },
    }


def _content_tokens(text):
    """Extract normalized content tokens (len >= 4, excluding stopwords)."""
    words = re.findall(r"[a-z0-9]+", text.lower())
    return {w for w in words if len(w) >= 4 and w not in STOPWORDS}


def evaluate_scenario(scenario):
    """Evaluate a scenario across 3 rubric steps, recording intermediate state after each."""
    trace = []

    # Step 1: Verify required structural fields.
    missing_fields = [
        field for field in REQUIRED_FIELDS if not str(scenario.get(field, "")).strip()
    ]
    complete = len(missing_fields) == 0
    step1_status = "pending" if complete else "fail"
    trace.append(
        {
            "step": "required_fields_check",
            "missing_fields": list(missing_fields),
            "complete": complete,
            "status_so_far": step1_status,
        }
    )

    # Step 2: Check structural keyword alignment between threat and control.
    if not complete:
        overlap_terms = []
        aligned = False
        step2_status = "fail"
    else:
        threat_tokens = _content_tokens(scenario["threat"])
        control_tokens = _content_tokens(scenario["control"])
        overlap_terms = sorted(threat_tokens & control_tokens)
        aligned = len(overlap_terms) > 0
        step2_status = "pending" if aligned else "review"
    trace.append(
        {
            "step": "threat_control_alignment_check",
            "overlap_terms": overlap_terms,
            "aligned": aligned,
            "status_so_far": step2_status,
        }
    )

    # Step 3: Finalize structural verdict (human review still judges explanation quality).
    final_status = "fail" if not complete else ("pass" if aligned else "review")
    trace.append(
        {
            "step": "finalize_verdict",
            "status_so_far": final_status,
            "human_review_judges_explanation": True,
        }
    )

    return {
        "scenario_id": scenario.get("scenario_id", "unnamed"),
        "status": final_status,
        "missing_fields": missing_fields,
        "overlap_terms": overlap_terms,
        "human_review_judges_explanation": True,
        "simulated_structural_rubric": True,
        "trace": trace,
    }


def verify_trace_invariant(result):
    """Verify the invariant linking intermediate step states to the final output."""
    trace = result["trace"]
    expected_steps = [
        "required_fields_check",
        "threat_control_alignment_check",
        "finalize_verdict",
    ]
    if [entry["step"] for entry in trace] != expected_steps:
        raise AssertionError("Trace steps do not match expected pipeline order.")

    step1, step2, step3 = trace
    if step1["complete"] != (len(step1["missing_fields"]) == 0):
        raise AssertionError("Step 1 completeness flag disagrees with missing_fields.")
    if result["status"] != step3["status_so_far"]:
        raise AssertionError("Final status disagrees with final trace state.")

    if not step1["complete"]:
        expected_final = "fail"
    elif not step2["aligned"]:
        expected_final = "review"
    else:
        expected_final = "pass"

    if result["status"] != expected_final:
        raise AssertionError(
            f"Invariant violated: expected status {expected_final}, got {result['status']}"
        )
    return True


def main(argv=None):
    """Run all three fictional scenarios or a single selected scenario."""
    parser = argparse.ArgumentParser(
        description="Structural security-scenario rubric with step trace (simulated)."
    )
    parser.add_argument(
        "--scenario",
        choices=["all", "complete_pass", "missing_asset_fail", "unrelated_control_review"],
        default="all",
        help="Run all three fictional scenarios or one specific scenario.",
    )
    args = parser.parse_args(argv)
    scenarios = get_scenarios()
    keys = list(scenarios.keys()) if args.scenario == "all" else [args.scenario]

    for key in keys:
        result = evaluate_scenario(scenarios[key])
        invariant_ok = verify_trace_invariant(result)
        steps_summary = " -> ".join(
            f"{s['step']}={s['status_so_far']}" for s in result["trace"]
        )
        print(
            f"{result['scenario_id']} (simulated): status={result['status']}, "
            f"missing={result['missing_fields']}, overlap={result['overlap_terms']}, "
            f"invariant_ok={invariant_ok}, trace=[{steps_summary}]"
        )


if __name__ == "__main__":
    main()
