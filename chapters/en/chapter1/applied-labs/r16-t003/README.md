# R16-T003: Token-Budget Preflight Comparison (Applied Lab)

Minimal local Python example extending [Natural Language Processing and Large Language Models](../../2.mdx).

## Concept Mapping

| Public symbol | Meaning in the lesson |
| --- | --- |
| `TOKENIZER_LABEL` | Explicitly marks `str.split()` as `"whitespace_teaching_approximation"` (not a model's real tokenizer) |
| `preflight_token_budget` | Direct step-by-step preflight check partitioning retained and truncated tokens |
| `independent_budget_check` | Simpler independent `min`/`max`/slice calculation on identical inputs |
| `EXPECTED_FIXTURES` | Expected-result table covering over-budget, exact-budget, empty input, and zero-budget cases |
| `compare_approaches` | Cross-checks the direct implementation against the independent calculation |

## Expected-Result Comparison Table

| Case | Prompt | Budget | Retained tokens | Removed count | Truncated |
| --- | --- | --- | --- | --- | --- |
| `over_budget` | `"one two three four"` | `3` | `["one", "two", "three"]` | `1` | `True` |
| `exact_budget` | `"one two three"` | `3` | `["one", "two", "three"]` | `0` | `False` |
| `empty_input` | `""` | `3` | `[]` | `0` | `False` |
| `zero_budget` | `"one two"` | `0` | `[]` | `2` | `True` |

Negative budgets (e.g., `-1`) are rejected with `ValueError`.

## Run Locally (Teaching Approximation)

Run all fixture comparisons:

```bash
python3 chapters/en/chapter1/applied-labs/r16-t003/example.py
```

Run a custom prompt/budget or check negative-budget rejection:

```bash
python3 chapters/en/chapter1/applied-labs/r16-t003/example.py --prompt "one two three four" --budget 3
python3 chapters/en/chapter1/applied-labs/r16-t003/example.py --prompt "one two" --budget -1
```

## Run Tests

```bash
python3 -m unittest discover -s chapters/en/chapter1/applied-labs/r16-t003 -p "test_*.py"
```

## Scope and Limitations

- Uses Python's `str.split()` as a **teaching approximation** only, not a real subword tokenizer (BPE, WordPiece, or SentencePiece).
- Requires only Python 3 standard library; makes no claims about real LLM token counts, model downloads, GPU usage, or API billing.
