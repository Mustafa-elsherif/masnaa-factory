"""Gradient-boosted trees as plain JSON, run the same way in Python and in the browser."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier

FORMAT = "masnaa-trees-1"


def export(model: HistGradientBoostingClassifier, names: tuple[str, ...]) -> dict:
    trees = []
    for (predictor,) in model._predictors:
        nodes = predictor.nodes
        trees.append({
            "feature": nodes["feature_idx"].tolist(),
            "threshold": [float(t) for t in nodes["num_threshold"]],
            "left": nodes["left"].tolist(),
            "right": nodes["right"].tolist(),
            "leaf": nodes["is_leaf"].astype(int).tolist(),
            "value": [float(v) for v in nodes["value"]],
            "missing_left": nodes["missing_go_to_left"].astype(int).tolist(),
        })  # fmt: skip
    return {"format": FORMAT, "features": list(names),
            "baseline": float(np.ravel(model._baseline_prediction)[0]), "trees": trees}  # fmt: skip


def check(payload: dict) -> dict:
    """Refuse a file whose trees point outside themselves, before any use."""
    if payload.get("format") != FORMAT or not isinstance(payload.get("trees"), list):
        raise ValueError("not a tree file")
    width = len(payload["features"])
    for tree in payload["trees"]:
        size = len(tree["value"])
        lists = [tree[k] for k in ("feature", "threshold", "left", "right", "leaf", "missing_left")]
        if any(len(x) != size for x in lists) or size == 0:
            raise ValueError("a tree's lists differ in length")
        for i in range(size):
            if not tree["leaf"][i] and not (
                0 <= tree["feature"][i] < width
                and i < tree["left"][i] < size
                and i < tree["right"][i] < size
            ):  # Children always come later, so walking a tree always ends.
                raise ValueError("a tree points outside itself")
    return payload


def score(payload: dict, x: np.ndarray) -> np.ndarray:
    """Log-odds of failure for each row, without scikit-learn."""
    out = np.full(len(x), payload["baseline"])
    for tree in payload["trees"]:
        for row in range(len(x)):
            node = 0
            while not tree["leaf"][node]:
                value = x[row, tree["feature"][node]]
                go_left = (
                    tree["missing_left"][node]
                    if np.isnan(value)
                    else (value <= tree["threshold"][node])
                )
                node = tree["left"][node] if go_left else tree["right"][node]
            out[row] += tree["value"][node]
    return out


def save(payload: dict, path: Path) -> None:
    path.write_text(json.dumps(payload, separators=(",", ":")) + "\n", encoding="utf-8")


def load(path: Path) -> dict:
    return check(json.loads(path.read_text(encoding="utf-8")))
