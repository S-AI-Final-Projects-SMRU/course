# R16-T001: Learning-Curve Diagnosis (Applied Lab)

Minimal local Python example extending [Understanding Learning Curves](../../5.mdx).

## Concept Mapping

| Public symbol | Meaning in the lesson |
| --- | --- |
| `train_losses` | Simulated in-sample training loss history across steps |
| `val_losses` | Simulated held-out validation loss history across steps |
| `diverging` | `True` when training loss drops while validation loss rises over the last two steps |
| `status` | `"overfitting_divergence"` when `diverging` is `True`, else `"no_divergence"` |
| `last_step` | 1-based step index where the two-step check is evaluated |
| `train_delta` / `val_delta` | Change between the second-to-last and last step for each curve |

## Run Locally (Simulated Fixtures)

```bash
python3 chapters/en/chapter3/applied-labs/r16-t001/example.py
```

## Run Tests

```bash
python3 -m unittest discover -s chapters/en/chapter3/applied-labs/r16-t001 -p "test_*.py"
```

## Scope and Limitations

- Uses small local simulated fixtures; no model download, GPU, or external tracking service is needed.
- Checks only the last two steps strictly (`train_delta < 0` and `val_delta > 0`). Unlike `EarlyStoppingCallback(early_stopping_patience=3)` in the lesson, it does not smooth noisy spikes or wait across multiple patience steps.
