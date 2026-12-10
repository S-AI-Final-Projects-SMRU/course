# R16-T004: Security-Scenario Rubric, State Trace & Invariant (Applied Lab)

Minimal local Python example extending [End-of-chapter Certificate](../../7.mdx).

## Concept Mapping

| Public symbol | Meaning in the lesson |
| --- | --- |
| `get_scenarios` | Returns three fictional Chapter 3 security scenarios (`asset`, `threat`, `control`, `residual_risk`) |
| `evaluate_scenario` | Runs the 3-step structural rubric and records intermediate state in `trace` after each step |
| `verify_trace_invariant` | Verifies the invariant linking step 1 (`complete`) and step 2 (`aligned`) states to the final `status` |

## Fictional Scenarios & Expected Outcomes

| Scenario ID | Structural Condition | Expected Status |
| --- | --- | --- |
| `complete_pass` | All 4 fields present; `control` aligns with `threat` (`['model', 'weights']`) | `pass` |
| `missing_asset_fail` | `asset` is empty (`missing_fields=['asset']`) | `fail` |
| `unrelated_control_review` | All 4 fields present; `control` has no structural overlap with `threat` | `review` |

## Run Locally (Simulated Fixtures)

Run all three scenarios:

```bash
python3 chapters/en/chapter3/applied-labs/r16-t004/example.py
```

Run an individual scenario:

```bash
python3 chapters/en/chapter3/applied-labs/r16-t004/example.py --scenario complete_pass
python3 chapters/en/chapter3/applied-labs/r16-t004/example.py --scenario missing_asset_fail
python3 chapters/en/chapter3/applied-labs/r16-t004/example.py --scenario unrelated_control_review
```

## Run Tests

```bash
python3 -m unittest discover -s chapters/en/chapter3/applied-labs/r16-t004 -p "test_*.py"
```

## Scope and Limitations

- The automated checker evaluates structural completeness (`asset`, `threat`, `control`, `residual_risk`) and normalized keyword overlap only; human review is required to judge explanation quality.
- Uses Python standard library only on fictional scenarios; does not connect to the live certificate quiz Space or make claims about real security posture or model behavior.
