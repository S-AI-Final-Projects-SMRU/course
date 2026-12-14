# R16-T010: Token-Budget Preflight & Scenario Assessment (Applied Lab)

Minimal local Python example extending [What to do when you get an error](../../2.mdx).

## Concept Mapping

| Public symbol | Role in the Chapter 8.2 lesson |
| --- | --- |
| `tokenize_approx` | Whitespace teaching approximation (`str.split()`), explicitly not a model's real tokenizer |
| `preflight_token_budget` | Preflight check validating `budget >= 0`, `str` prompt, retained tokens, and truncation |
| `get_applied_questions` | Three applied questions: predict an output, diagnose a failure, and choose a boundary policy |
| `verify_applied_questions` | Executes the factual check function attached to each applied question |

## Fixtures & Expected Outcomes

| Scenario | Prompt | Budget | Expected Result |
| --- | --- | --- | --- |
| `over_budget` | `"one two three four"` | `3` | `retained=['one', 'two', 'three']`, `removed_count=1`, `truncated=True` |
| `empty_input` | `""` | `3` | `retained=[]`, `removed_count=0`, `truncated=False` |
| `negative_budget` | `"one two"` | `-1` | Rejected (`ValueError: budget must be non-negative, got -1.`) |

## Run Locally (Whitespace Teaching Approximation)

```bash
python3 chapters/en/chapter8/applied-labs/r16-t010/example.py
```

Run a single fixture:

```bash
python3 chapters/en/chapter8/applied-labs/r16-t010/example.py --scenario over_budget
python3 chapters/en/chapter8/applied-labs/r16-t010/example.py --scenario empty_input
python3 chapters/en/chapter8/applied-labs/r16-t010/example.py --scenario negative_budget
```

## Run Tests

```bash
python3 -m unittest discover -s chapters/en/chapter8/applied-labs/r16-t010 -p "test_*.py"
```

## Scope and Limitations

- **Teaching approximation only:** `str.split()` splits on whitespace and is **not** a model's real tokenizer (BPE/WordPiece/Unigram, special tokens, or tensor shapes).
- Uses Python standard library only on small local fixtures; does not load `transformers` pipelines, PyTorch/TensorFlow tensors, or Hugging Face Hub repositories.
