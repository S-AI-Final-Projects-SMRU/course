# R16-T007: Interface Callback Contract & Worked Example (Applied Lab)

Minimal local Python example extending [Understanding the Interface class](../../3.mdx).

## Concept Mapping

| Public symbol | Role in the Chapter 9.3 lesson |
| --- | --- |
| `INTERFACE_CONTRACT` | Declares `fn`, `inputs`, and `outputs` shapes matching `gr.Interface` |
| `WORKED_EXAMPLES` | Published normal, empty, and non-string worked cases with intermediate tokens |
| `validate_text_input` | Validates string input independently of `gr.Textbox` |
| `analyze_text` | Pure `fn` callback returning validated `word_count` and `unique_count` |
| `analyze_text_worked` | Produces the worked input -> tokens -> unique_tokens -> output trace |
| `check_worked_examples` | Verifies every worked case against its expected output or error, raising `AssertionError` on mismatch |
| `validate_output_schema` | Validates output dictionary keys, types, and invariants independently of UI |

## Worked Input-to-Output Table

| Scenario | Input | Intermediate Tokens | Expected Output / Error |
| --- | --- | --- | --- |
| `normal` | `"red red apple"` | `['red', 'red', 'apple']` | `{"word_count": 3, "unique_count": 2}` |
| `empty` | `""` | `[]` | `{"word_count": 0, "unique_count": 0}` |
| `nonstring` | `123` | *(rejected before split)* | `TypeError: Expected str input, got int.` |

## Run Locally (Simulated Local Callback)

```bash
python3 chapters/en/chapter9/applied-labs/r16-t007/example.py
```

Run a single scenario:

```bash
python3 chapters/en/chapter9/applied-labs/r16-t007/example.py --scenario normal
python3 chapters/en/chapter9/applied-labs/r16-t007/example.py --scenario empty
python3 chapters/en/chapter9/applied-labs/r16-t007/example.py --scenario nonstring
```

## Run Regression Tests

```bash
python3 -m unittest discover -s chapters/en/chapter9/applied-labs/r16-t007 -p "test_*.py"
```

## Scope and Limitations

- Uses a simulated local Python standard-library callback (`str.split()`) and static fixtures only.
- Does **not** start a Gradio web server, render `gr.Interface` browser widgets or `gr.Audio` components, call `launch(share=...)`, or execute live `transformers` pipelines.
