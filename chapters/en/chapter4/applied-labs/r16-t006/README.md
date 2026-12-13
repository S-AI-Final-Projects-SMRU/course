# R16-T006: Pretrained Model Selection Decision Table & Refactor (Applied Lab)

Minimal local Python example extending [Using pretrained models](../../2.mdx).

## Concept Mapping

| Public symbol | Role in the Chapter 4.2 lesson |
| --- | --- |
| `get_scenarios` | Normal, boundary (task mismatch), and missing-information fixtures with lesson-tied rationales |
| `decide_pretrained_baseline` | Baseline decision function keeping fact validation and routing inline |
| `find_missing_facts` | Extracted named responsibility checking required string and boolean facts |
| `decide_pretrained_refactored` | Refactored evaluator delegating to `find_missing_facts` with the same contract |
| `check_decision_table` | Verifies every scenario against its explicit expected decision |
| `verify_baseline_refactored_equivalence` | Proves before/after output equivalence across all scenarios |

## Scenarios & Expected Decisions

| Scenario ID | Key Input Facts | Expected Decision |
| --- | --- | --- |
| `normal` | `camembert-base`, `fill-mask` == `fill-mask`, limits checked, `prefer_auto_class=True` | `use_auto_class` |
| `boundary` | `camembert-base`, `target_task="text-classification"` vs `checkpoint_task="fill-mask"` | `reject_task_mismatch` |
| `missing_info` | `checkpoint_task=""`, `has_model_card_limits=None` | `review_missing_info` |

## Run Locally (Simulated Local Fixtures)

```bash
python3 chapters/en/chapter4/applied-labs/r16-t006/example.py
```

Run a single scenario:

```bash
python3 chapters/en/chapter4/applied-labs/r16-t006/example.py --scenario normal
python3 chapters/en/chapter4/applied-labs/r16-t006/example.py --scenario boundary
python3 chapters/en/chapter4/applied-labs/r16-t006/example.py --scenario missing_info
```

## Run Tests

```bash
python3 -m unittest discover -s chapters/en/chapter4/applied-labs/r16-t006 -p "test_*.py"
```

## Scope and Limitations

- Uses static local Python fixtures and the Python standard library only.
- Automated checks verify deterministic decision routing and baseline/refactored equivalence; human review is required to confirm each rationale matches the lesson.
- Does **not** query the live Hugging Face Hub, download checkpoints or model cards, or run PyTorch/TensorFlow inference.
