"""Draw stated risk against how often runs really failed, from docs/results.json."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

DOCS = Path(__file__).resolve().parent.parent / "docs"


def main() -> None:
    rows = json.loads((DOCS / "results.json").read_text())["calibration"]
    fig, ax = plt.subplots(figsize=(4.6, 4), layout="constrained")
    ax.plot([0, 1], [0, 1], color="#bbb", linestyle="--")
    ax.scatter([r["mean_predicted"] for r in rows], [r["observed"] for r in rows],
               s=[30 + r["runs"] / 6 for r in rows], color="#2f7d6d")  # fmt: skip
    for r in rows:
        ax.annotate(f"{r['runs']} runs", (r["mean_predicted"], r["observed"]), (8, -4),
                    textcoords="offset points", fontsize=8)  # fmt: skip
    ax.set_xlabel("Stated risk")
    ax.set_ylabel("Share that failed")
    ax.set_title("Last 1,500 runs", loc="left", fontsize=10)
    ax.spines[["top", "right"]].set_visible(False)
    fig.savefig(DOCS / "calibration.png", dpi=160, facecolor="white")


if __name__ == "__main__":
    main()
