"""Draw the README charts from docs/results.json."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

DOCS = Path(__file__).resolve().parent.parent / "docs"


def main() -> None:
    report = json.loads((DOCS / "results.json").read_text())
    names = ["Logistic regression, raw readings", "Boosted trees, raw readings",
             "Boosted trees, raw and physics", "Author's rules, three modes"]  # fmt: skip
    labels = ["Logistic regression", "Trees, raw readings", "Trees with physics", "Author's rules"]
    rows = [report["models"][n]["test"] for n in names]
    fig, ax = plt.subplots(figsize=(8, 3.2), layout="constrained")
    y = range(len(rows))
    ax.barh(y, [r["caught"] for r in rows], color="#2f7d6d", height=0.55, label="caught")
    ax.barh(y, [r["missed"] for r in rows], left=[r["caught"] for r in rows], color="#e7b25a",
            height=0.55, label="missed")  # fmt: skip
    for i, r in enumerate(rows):
        ax.annotate(f"{r['false_alarms']} false alarms", (r["failures"] + 0.6, i), va="center",
                    fontsize=9, color="#555")  # fmt: skip
    ax.set_yticks(list(y), labels)
    ax.invert_yaxis()
    ax.set_xlim(0, 40)
    ax.set_title(
        f"{rows[0]['failures']} failures in the 1,500 latest runs", loc="left", fontsize=10
    )
    ax.legend(frameon=False, loc="lower right")
    ax.spines[["top", "right"]].set_visible(False)
    fig.savefig(DOCS / "results.png", dpi=160, facecolor="white")


if __name__ == "__main__":
    main()
