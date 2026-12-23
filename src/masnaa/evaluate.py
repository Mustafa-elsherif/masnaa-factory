"""Choosing an alarm level by cost, and scoring with intervals honest about few failures."""

from __future__ import annotations

import numpy as np
from sklearn.metrics import average_precision_score


def choose_threshold(prob: np.ndarray, failed: np.ndarray, miss: float, alarm: float) -> float:
    """The alarm level with the lowest total cost on held-out runs."""
    candidates = np.unique(np.concatenate([[0.0, 1.0], prob]))
    costs = [miss * np.sum((prob < t) & (failed == 1)) + alarm * np.sum(prob >= t)
             for t in candidates]  # fmt: skip
    return float(candidates[int(np.argmin(costs))])


def at_threshold(prob: np.ndarray, failed: np.ndarray, threshold: float) -> dict:
    alarm = prob >= threshold
    caught = int(np.sum(alarm & (failed == 1)))
    return {
        "failures": int(failed.sum()),
        "caught": caught,
        "missed": int(failed.sum()) - caught,
        "false_alarms": int(np.sum(alarm & (failed == 0))),
        "alarms_per_1000_runs": round(1000 * float(alarm.mean()), 1),
    }


def bootstrap(prob: np.ndarray, failed: np.ndarray, rounds: int = 2000, seed: int = 7):
    """95% interval of average precision, resampling runs."""
    rng = np.random.default_rng(seed)
    values = []
    for _ in range(rounds):
        pick = rng.integers(0, len(prob), len(prob))
        if failed[pick].any():
            values.append(average_precision_score(failed[pick], prob[pick]))
    low, high = np.percentile(values, [2.5, 97.5])
    return round(float(low), 3), round(float(high), 3)
