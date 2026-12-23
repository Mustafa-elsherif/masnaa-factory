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


def profile(reference: np.ndarray, names: tuple[str, ...], bins: int = 10) -> dict:
    """Bin edges and shares of the training runs, small enough to ship with the model."""
    out = {}
    for i, name in enumerate(names):
        edges = np.unique(np.quantile(reference[:, i], np.linspace(0, 1, bins + 1)))
        inner = edges[1:-1]
        shares = np.histogram(reference[:, i], np.r_[-np.inf, inner, np.inf])[0] / len(reference)
        out[name] = {"edges": [round(float(e), 6) for e in inner],
                     "shares": [round(float(s), 6) for s in shares]}  # fmt: skip
    return out


def against_profile(stored: dict, current: np.ndarray, names: tuple[str, ...]) -> dict:
    """The same index as ``stability``, from the shipped profile instead of the raw runs."""
    result = {}
    for i, name in enumerate(names):
        edges = np.r_[-np.inf, stored[name]["edges"], np.inf]
        expected = np.clip(np.array(stored[name]["shares"]), 1e-4, None)
        actual = np.clip(np.histogram(current[:, i], edges)[0] / len(current), 1e-4, None)
        value = float(np.sum((actual - expected) * np.log(actual / expected)))
        result[name] = {"index": round(value, 4), "verdict": verdict(value)}
    return result


def report(reference: np.ndarray, current: np.ndarray, names: tuple[str, ...]) -> dict:
    return {
        name: {"index": round(v, 4), "verdict": verdict(v)}
        for name, v in ((n, stability(reference[:, i], current[:, i])) for i, n in enumerate(names))
    }
