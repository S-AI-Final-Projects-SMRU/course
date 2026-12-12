# R16-T005: UI Callback Contract & Offline Service Adapter (Applied Lab)

Minimal local Python example extending [Gradio, check!](../../8.mdx).

## Concept Mapping

| Public symbol | Role in the Chapter 9 lesson |
| --- | --- |
| `run_text_analysis_callback` | Pure Gradio-style `fn` callback wired between input and output schemas |
| `validate_text_input` | Validates string input independently of `gr.Textbox` |
| `local_text_adapter` | Deterministic offline callable adapter replacing an external model or Space |
| `validate_output_schema` | Validates `word_count` and `unique_count` independently of UI output components |

## Fixtures & Expected Outcomes

| Scenario | Input | Expected Result |
| --- | --- | --- |
| `normal` | `"red red apple"` | `word_count=3`, `unique_count=2` |
| `empty` | `""` | `word_count=0`, `unique_count=0` |
| `nonstring` | `123` | Rejected with `TypeError` |

## Run Locally (Simulated Local Adapter)

Run all fixtures:

```bash
python3 chapters/en/chapter9/applied-labs/r16-t005/example.py
```

Run one scenario:

```bash
python3 chapters/en/chapter9/applied-labs/r16-t005/example.py --scenario normal
python3 chapters/en/chapter9/applied-labs/r16-t005/example.py --scenario empty
python3 chapters/en/chapter9/applied-labs/r16-t005/example.py --scenario nonstring
```

## Run Tests

```bash
python3 -m unittest discover -s chapters/en/chapter9/applied-labs/r16-t005 -p "test_*.py"
```

## Scope and Limitations

- Uses a deterministic local `str.split()` adapter and Python standard library only.
- Does **not** establish real Gradio server or widget rendering (`gr.Interface`, `gr.Textbox`, `gr.JSON`), browser event handling, network latency or timeouts, authentication/rate limits, real model tokenization, or live ML model/Space behavior.
