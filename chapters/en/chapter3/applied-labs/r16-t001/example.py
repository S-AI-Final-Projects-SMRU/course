"""Minimal learning-curve divergence detector using simulated loss fixtures."""


def diagnose_learning_curve(train_losses, val_losses):
    """Flag overfitting divergence when training loss falls and validation rises.

    Args:
        train_losses: Sequence of in-sample training loss values across steps.
        val_losses: Sequence of held-out validation loss values across steps.

    Returns:
        A dict connecting the two-step heuristic check back to lesson concepts.
    """
    if len(train_losses) != len(val_losses):
        raise ValueError("train_losses and val_losses must have the same length.")
    if len(train_losses) < 2:
        raise ValueError("At least two steps are required to inspect the last two steps.")

    train_delta = train_losses[-1] - train_losses[-2]
    val_delta = val_losses[-1] - val_losses[-2]
    diverging = train_delta < 0 and val_delta > 0

    return {
        "diverging": diverging,
        "status": "overfitting_divergence" if diverging else "no_divergence",
        "last_step": len(train_losses),
        "train_delta": round(train_delta, 6),
        "val_delta": round(val_delta, 6),
    }


def main():
    """Run local simulated fixtures illustrating diverging vs. healthy curves."""
    fixtures = [
        ("diverging_fixture (simulated)", [0.8, 0.5, 0.3], [0.9, 0.6, 0.7]),
        ("healthy_fixture (simulated)", [0.8, 0.5, 0.3], [0.9, 0.6, 0.4]),
    ]
    for label, train_losses, val_losses in fixtures:
        result = diagnose_learning_curve(train_losses, val_losses)
        print(
            f"{label}: diverging={result['diverging']}, "
            f"status={result['status']}, last_step={result['last_step']}, "
            f"train_delta={result['train_delta']}, val_delta={result['val_delta']}"
        )


if __name__ == "__main__":
    main()
