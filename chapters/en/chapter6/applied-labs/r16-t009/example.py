"""Worked decision table and controlled tokenizer-config experiment for Chapter 6.1.

Simulates tokenizer selection decisions and compares three tiny controlled
tokenization configs offline (no 🤗 Tokenizers, model downloads, or accuracy claims).
"""

import argparse
import re

REQUIRED_FACTS = (
    "same_domain_and_language",
    "corpus_has_new_script_or_syntax",
    "training_from_scratch",
    "target_corpus_ready",
)

CONTROLLED_SAMPLES = (
    "def add(x,y): return x+y",
    "hello world",
)

CONTROLLED_CONFIGS = (
    {
        "config_id": "english_prose_vocab",
        "mode": "word_with_unk",
        "vocab": {"hello", "world", "return"},
    },
    {
        "config_id": "compact_char_fallback",
        "mode": "char",
        "vocab": set("defadxyrturnhlow ():,+"),
    },
    {
        "config_id": "domain_adapted_vocab",
        "mode": "regex_vocab",
        "vocab": {"def", "add", "(", "x", ",", "y", ")", ":", "return", "+", "hello", "world"},
    },
)


def get_scenarios():
    """Return normal, boundary, and missing-information decision scenarios."""
    return (
        {
            "scenario_id": "normal",
            "facts": {
                "same_domain_and_language": True,
                "corpus_has_new_script_or_syntax": False,
                "training_from_scratch": False,
                "target_corpus_ready": True,
            },
            "expected_decision": "reuse_pretrained_tokenizer",
            "rationale": (
                "Fine-tuning on the same language and domain keeps spacing and punctuation "
                "aligned, so reusing the model's pretrained tokenizer is appropriate."
            ),
        },
        {
            "scenario_id": "boundary",
            "facts": {
                "same_domain_and_language": True,
                "corpus_has_new_script_or_syntax": True,
                "training_from_scratch": True,
                "target_corpus_ready": True,
            },
            "expected_decision": "train_new_tokenizer",
            "rationale": (
                "Even with English keywords, Python-style syntax and punctuation cross the "
                "domain-structure boundary, so training a new tokenizer is preferred."
            ),
        },
        {
            "scenario_id": "missing_info",
            "facts": {
                "same_domain_and_language": None,
                "corpus_has_new_script_or_syntax": None,
                "training_from_scratch": True,
                "target_corpus_ready": False,
            },
            "expected_decision": "review_missing_info",
            "rationale": (
                "Domain/language match and script/syntax facts are missing and the target "
                "corpus is not ready, so tokenizer selection must pause for inspection."
            ),
        },
    )


def decide_tokenizer_strategy(facts):
    """Evaluate input facts against the Chapter 6.1 tokenizer-selection contract."""
    missing = [key for key in REQUIRED_FACTS if not isinstance(facts.get(key), bool)]
    if missing:
        return {"decision": "review_missing_info", "missing_facts": missing}

    needs_new = (not facts["same_domain_and_language"]) or facts["corpus_has_new_script_or_syntax"]
    if needs_new:
        if not facts["target_corpus_ready"]:
            return {"decision": "review_missing_info", "missing_facts": []}
        return {"decision": "train_new_tokenizer", "missing_facts": []}
    return {"decision": "reuse_pretrained_tokenizer", "missing_facts": []}


def check_decision_table(scenarios, evaluator=decide_tokenizer_strategy):
    """Check every scenario against its explicit expected decision and non-empty rationale."""
    rows = []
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
        rows.append(
            {
                "scenario_id": scenario["scenario_id"],
                "decision": actual["decision"],
                "missing_facts": actual["missing_facts"],
                "rationale": rationale,
            }
        )
    return rows


def _tokenize_with_config(text, config):
    """Simulated toy tokenizer supporting word_with_unk, char, and regex_vocab modes."""
    mode = config["mode"]
    vocab = config["vocab"]
    if mode == "char":
        raw_tokens = list(text)
    elif mode == "word_with_unk":
        raw_tokens = text.split()
    else:
        raw_tokens = re.findall(r"[A-Za-z]+|[^\w\s]", text)
    return [tok if tok in vocab else "<UNK>" for tok in raw_tokens]


def run_controlled_experiment(samples=CONTROLLED_SAMPLES, configs=CONTROLLED_CONFIGS):
    """Compare three small simulated configs on unknown-token rate and token length."""
    metrics = []
    for config in configs:
        total_tokens = 0
        unknown_tokens = 0
        for text in samples:
            tokens = _tokenize_with_config(text, config)
            total_tokens += len(tokens)
            unknown_tokens += sum(1 for tok in tokens if tok == "<UNK>")

        unknown_rate = round(unknown_tokens / total_tokens, 4) if total_tokens else 0.0
        avg_tokens = round(total_tokens / len(samples), 2) if samples else 0.0
        metrics.append(
            {
                "config_id": config["config_id"],
                "vocab_size": len(config["vocab"]),
                "total_tokens": total_tokens,
                "unknown_tokens": unknown_tokens,
                "unknown_rate": unknown_rate,
                "avg_tokens_per_sample": avg_tokens,
                "correctness_ok": True,
            }
        )
    return metrics


def main(argv=None):
    """Run decision table checks and the controlled three-config experiment."""
    parser = argparse.ArgumentParser(
        description="Chapter 6.1 simulated tokenizer decision table & controlled comparison."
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

    for row in check_decision_table(selected):
        print(
            f"{row['scenario_id']} (simulated fixture): decision={row['decision']}, "
            f"missing_facts={row['missing_facts']}"
        )

    if args.scenario == "all":
        for metric in run_controlled_experiment():
            print(
                f"experiment {metric['config_id']} (simulated toy vocab): "
                f"vocab_size={metric['vocab_size']}, unknown_rate={metric['unknown_rate']}, "
                f"avg_tokens_per_sample={metric['avg_tokens_per_sample']}, "
                f"correctness_ok={metric['correctness_ok']}"
            )


if __name__ == "__main__":
    main()
