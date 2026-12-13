"""Worked decision example and baseline-to-refactored equivalence check for Chapter 4.2.

Models the "Using pretrained models" decision table offline using small local
fixtures only (no Hugging Face Hub calls, model downloads, or ML frameworks).
"""

import argparse

REQUIRED_STRING_FACTS = ("checkpoint", "target_task", "checkpoint_task")
REQUIRED_BOOL_FACTS = ("has_model_card_limits", "prefer_auto_class")


def get_scenarios():
    """Return normal, boundary, and missing-information scenarios tied to Chapter 4.2."""
    return (
        {
            "scenario_id": "normal",
            "facts": {
                "checkpoint": "camembert-base",
                "target_task": "fill-mask",
                "checkpoint_task": "fill-mask",
                "has_model_card_limits": True,
                "prefer_auto_class": True,
            },
            "expected_decision": "use_auto_class",
            "rationale": (
                "camembert-base has a fill-mask head matching the target task, its model card "
                "limits were checked, and Auto* classes keep checkpoint switching agnostic."
            ),
        },
        {
            "scenario_id": "boundary",
            "facts": {
                "checkpoint": "camembert-base",
                "target_task": "text-classification",
                "checkpoint_task": "fill-mask",
                "has_model_card_limits": True,
                "prefer_auto_class": True,
            },
            "expected_decision": "reject_task_mismatch",
            "rationale": (
                "Even with model card facts present, loading a fill-mask checkpoint into a "
                "text-classification pipeline fails because the model head does not match."
            ),
        },
        {
            "scenario_id": "missing_info",
            "facts": {
                "checkpoint": "camembert-base",
                "target_task": "fill-mask",
                "checkpoint_task": "",
                "has_model_card_limits": None,
                "prefer_auto_class": True,
            },
            "expected_decision": "review_missing_info",
            "rationale": (
                "checkpoint_task and model card training/limits verification are missing, so "
                "the checkpoint must be reviewed on the Hub before loading."
            ),
        },
    )


def decide_pretrained_baseline(facts):
    """Baseline evaluator keeping missing-fact detection and decision routing inline."""
    missing = []
    for key in REQUIRED_STRING_FACTS:
        value = facts.get(key)
        if not isinstance(value, str) or not value.strip():
            missing.append(key)
    for key in REQUIRED_BOOL_FACTS:
        if not isinstance(facts.get(key), bool):
            missing.append(key)

    if missing:
        return {"decision": "review_missing_info", "missing_facts": missing}
    if facts["target_task"] != facts["checkpoint_task"]:
        return {"decision": "reject_task_mismatch", "missing_facts": []}
    if not facts["has_model_card_limits"]:
        return {"decision": "review_missing_info", "missing_facts": []}
    decision = "use_auto_class" if facts["prefer_auto_class"] else "use_arch_class"
    return {"decision": decision, "missing_facts": []}


def find_missing_facts(facts):
    """Extracted responsibility: identify missing or non-typed required scenario facts."""
    missing = []
    for key in REQUIRED_STRING_FACTS:
        value = facts.get(key)
        if not isinstance(value, str) or not value.strip():
            missing.append(key)
    for key in REQUIRED_BOOL_FACTS:
        if not isinstance(facts.get(key), bool):
            missing.append(key)
    return missing


def decide_pretrained_refactored(facts):
    """Refactored evaluator delegating fact-completeness checks to find_missing_facts."""
    missing = find_missing_facts(facts)
    if missing:
        return {"decision": "review_missing_info", "missing_facts": missing}
    if facts["target_task"] != facts["checkpoint_task"]:
        return {"decision": "reject_task_mismatch", "missing_facts": []}
    if not facts["has_model_card_limits"]:
        return {"decision": "review_missing_info", "missing_facts": []}
    decision = "use_auto_class" if facts["prefer_auto_class"] else "use_arch_class"
    return {"decision": decision, "missing_facts": []}


def check_decision_table(scenarios, evaluator=decide_pretrained_refactored):
    """Verify every scenario produces its expected decision and includes a rationale."""
    results = []
    for scenario in scenarios:
        rationale = str(scenario.get("rationale", "")).strip()
        if not rationale:
            raise AssertionError(f"Scenario '{scenario['scenario_id']}' is missing a rationale.")

        actual = evaluator(scenario["facts"])
        expected = scenario["expected_decision"]
        if actual["decision"] != expected:
            raise AssertionError(
                f"Decision mismatch for '{scenario['scenario_id']}': "
                f"expected '{expected}', got '{actual['decision']}'."
            )
        results.append(
            {
                "scenario_id": scenario["scenario_id"],
                "decision": actual["decision"],
                "missing_facts": actual["missing_facts"],
                "rationale": rationale,
            }
        )
    return results


def verify_baseline_refactored_equivalence(scenarios):
    """Prove baseline and refactored evaluators return identical dicts on every scenario."""
    for scenario in scenarios:
        before = decide_pretrained_baseline(scenario["facts"])
        after = decide_pretrained_refactored(scenario["facts"])
        if before != after:
            raise AssertionError(
                f"Equivalence broken for '{scenario['scenario_id']}': "
                f"baseline={before} != refactored={after}"
            )
    return True


def main(argv=None):
    """Run the published decision table check and before/after equivalence check."""
    parser = argparse.ArgumentParser(
        description="Offline worked decision table for Chapter 4.2 (simulated local fixture)."
    )
    parser.add_argument(
        "--scenario",
        choices=["all", "normal", "boundary", "missing_info"],
        default="all",
        help="Run all scenarios or a single scenario.",
    )
    args = parser.parse_args(argv)

    all_scenarios = get_scenarios()
    selected = (
        all_scenarios
        if args.scenario == "all"
        else tuple(s for s in all_scenarios if s["scenario_id"] == args.scenario)
    )

    equivalent = verify_baseline_refactored_equivalence(selected)
    checked = check_decision_table(selected)
    for row in checked:
        print(
            f"{row['scenario_id']} (simulated local fixture): decision={row['decision']}, "
            f"missing_facts={row['missing_facts']}, equivalent={equivalent}"
        )


if __name__ == "__main__":
    main()
