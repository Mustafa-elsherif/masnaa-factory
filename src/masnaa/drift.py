"""Has the line changed since the model learned it? Population stability by reading."""

from __future__ import annotations

import numpy as np

# Usual reading of the index: below 0.1 stable, 0.1 to 0.25 worth a look, above 0.25 changed.
WATCH, CHANGED = 0.1, 0.25


def stability(reference: np.ndarray, current: np.ndarray, bins: int = 10) -> float:
    """Population stability index between two samples of one reading."""
    edges = np.unique(np.quantile(reference, np.linspace(0, 1, bins + 1)))
    if len(edges) < 3:
        return 0.0
    edges[0], edges[-1] = -np.inf, np.inf
    expected = np.histogram(reference, edges)[0] / len(reference)
    actual = np.histogram(current, edges)[0] / len(current)
    expected, actual = np.clip(expected, 1e-4, None), np.clip(actual, 1e-4, None)
    return float(np.sum((actual - expected) * np.log(actual / expected)))


def verdict(value: float) -> str:
    return "changed" if value > CHANGED else "watch" if value > WATCH else "stable"


def report(reference: np.ndarray, current: np.ndarray, names: tuple[str, ...]) -> dict:
    return {
        name: {"index": round(v, 4), "verdict": verdict(v)}
        for name, v in ((n, stability(reference[:, i], current[:, i])) for i, n in enumerate(names))
    }
