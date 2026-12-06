# R16-T002: Reproducible-Error Report & Boundary Fixture (Applied Lab)

Minimal local Python example extending [Asking for help on the forums](../../3.mdx).

## Concept Mapping

| Public symbol / case | Meaning in the lesson |
| --- | --- |
| `MAX_SEQ_LENGTH = 512` | Simulated position-embedding limit of `distilbert-base-uncased` |
| `valid` (`1` token) | Smallest valid input (`1 <= len(tokens) <= 512`) |
| `boundary` (`512` tokens) | Exact upper valid boundary (`len(tokens) == max_length`); succeeds |
| `invalid` (`513` tokens) | Smallest triggering input (`len(tokens) > max_length`); raises `IndexError` |
| `build_error_report` | Collects `environment`, `exact_command`, `expected_result`, `actual_result`, and `traceback` without secrets |

## Boundary Decision

Valid token sequences satisfy `1 <= len(tokens) <= max_length` (`512` by default). Empty sequences (`0` tokens) raise `ValueError`, `1` token is the smallest valid sequence, `512` tokens is the exact upper boundary that succeeds, and `513` tokens is the smallest invalid sequence that triggers `IndexError: index out of range in self`. Removing the 513th token restores the `512`-token boundary case and makes execution succeed.

## Run Locally (Simulated Fixtures)

Print the valid/boundary summary and the 5-field diagnostic report:

```bash
python3 chapters/en/chapter8/applied-labs/r16-t002/example.py
```

Reproduce the uncaught `IndexError` in a fresh process, then run the `512`-token boundary case (triggering token removed):

```bash
python3 chapters/en/chapter8/applied-labs/r16-t002/example.py --case invalid
python3 chapters/en/chapter8/applied-labs/r16-t002/example.py --case boundary
```

## Run Tests

```bash
python3 -m unittest discover -s chapters/en/chapter8/applied-labs/r16-t002 -p "test_*.py"
```

## Scope and Limitations

- Uses Python standard library only with simulated token-list fixtures; no `transformers` or `torch` installation, model download, GPU, or external forum/API credentials are required.
- Simulates only the sequence-length boundary check (`len(tokens) > 512`). It does not reproduce real PyTorch tensor indexing internals, `transformers` tokenizer length warnings, GPU memory behavior, or remote Hugging Face Hub responses.
