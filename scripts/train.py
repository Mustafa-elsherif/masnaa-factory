"""Compare the models on later runs, then ship the chosen one for the page and the CLI."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from masnaa import drift, features, rules, tools, trees
from masnaa.data import MODE_NAMES, MODES, fetch, read, split
from masnaa.evaluate import at_threshold, bootstrap, choose_threshold

ROOT = Path(__file__).resolve().parent.parent


def boosted(seed: int = 7) -> HistGradientBoostingClassifier:
    return HistGradientBoostingClassifier(
        max_iter=300, learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=10,
        l2_regularization=1.0, early_stopping=False, random_state=seed,
    )  # fmt: skip


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--miss", type=float, default=10, help="cost of a missed failure")
    parser.add_argument("--alarm", type=float, default=1, help="cost of one inspection")
    args = parser.parse_args()
    data = read(fetch(ROOT / "data" / "ai4i2020.csv"))
    train, valid, test = split(data)
    candidates = {
        "Logistic regression, raw readings": (
            make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000)), features.raw),
        "Boosted trees, raw readings": (boosted(), features.raw),
        "Boosted trees, raw and physics": (boosted(), features.both),
    }  # fmt: skip
    report: dict = {"runs": {"train": len(train), "valid": len(valid), "test": len(test)},
                    "failures": {"train": int(train.failed.sum()), "valid": int(valid.failed.sum()),
                                 "test": int(test.failed.sum())},
                    "costs": {"missed_failure": args.miss, "inspection": args.alarm},
                    "models": {}}  # fmt: skip
    for name, (model, make) in candidates.items():
        model.fit(make(train), train.failed)
        p_valid = model.predict_proba(make(valid))[:, 1]
        p_test = model.predict_proba(make(test))[:, 1]
        threshold = choose_threshold(p_valid, valid.failed, args.miss, args.alarm)
        report["models"][name] = {
            "valid_average_precision": round(average_precision_score(valid.failed, p_valid), 3),
            "test_average_precision": round(average_precision_score(test.failed, p_test), 3),
            "test_ci95": bootstrap(p_test, test.failed),
            "threshold": round(threshold, 4),
            "test": at_threshold(p_test, test.failed, threshold),
        }
        print(name, report["models"][name], flush=True)

    # The rules, as a reference: they cover three of the five modes.
    fired = rules.predict(test).any(1)
    report["models"]["Author's rules, three modes"] = {
        "test": at_threshold(fired.astype(float), test.failed, 0.5)
    }

    best = "Boosted trees, raw and physics"
    model, make = candidates[best]
    p_test = model.predict_proba(make(test))[:, 1]
    threshold = report["models"][best]["threshold"]
    alarm = p_test >= threshold
    report["by_mode"] = {
        MODE_NAMES[m]: {"failures": int(test.modes[:, i].sum()),
                        "caught": int((alarm & (test.modes[:, i] == 1)).sum())}
        for i, m in enumerate(MODES)
    }  # fmt: skip
    importance = permutation_importance(
        model,
        make(valid),
        valid.failed,
        scoring="average_precision",
        n_repeats=10,
        random_state=7,
    ).importances_mean
    ranked = sorted(zip(features.NAMES, importance, strict=True), key=lambda kv: -kv[1])
    report["importance"] = {name: round(float(value), 4) for name, value in ranked}
    report["drift_train_to_test"] = drift.report(features.both(train), features.both(test),
                                                 features.NAMES)  # fmt: skip
    probabilities = model.predict_proba(make(test))[:, 1]
    edges = [0, 0.01, 0.05, 0.2, 0.5, 1.0001]
    report["calibration"] = [
        {"predicted": f"{a:.0%} to {min(b, 1):.0%}", "runs": int(m.sum()),
         "mean_predicted": round(float(probabilities[m].mean()), 4),
         "observed": round(float(test.failed[m].mean()), 4)}
        for a, b in zip(edges, edges[1:], strict=False)
        if (m := (probabilities >= a) & (probabilities < b)).any()
    ]  # fmt: skip
    # The tool policy is chosen on all earlier runs and priced on the later ones.
    earlier = train.take(np.arange(len(train)))
    chosen = tools.best_limit(earlier, change=args.alarm, failure=args.miss)
    report["tool_change"] = {
        "chosen_on_training_runs": chosen,
        "on_test_runs": tools.policy_cost(test, chosen["limit_min"], args.alarm, args.miss),
        "no_policy_on_test_runs": tools.policy_cost(test, 10_000, args.alarm, args.miss),
    }
    profile = drift.profile(features.both(train), features.NAMES)
    (ROOT / "src" / "masnaa" / "profile.json").write_text(json.dumps(profile) + "\n")
    payload = trees.export(model, features.NAMES)
    payload["threshold"] = threshold
    payload["costs"] = report["costs"]
    if not np.allclose(trees.score(payload, make(test)), model.decision_function(make(test))):
        raise SystemExit("the exported trees disagree with the model")
    trees.save(payload, ROOT / "src" / "masnaa" / "model.json")
    trees.save(payload, ROOT / "docs" / "model.json")
    # The page replays the test runs, which the model never saw.
    replay = {
        k: np.round(getattr(test, k), 2).tolist()
        for k in ("kind", "air", "process", "speed", "torque", "wear", "failed")
    }
    replay["mode"] = [MODE_NAMES[MODES[int(np.argmax(r))]] if r.any() else "" for r in test.modes]
    (ROOT / "docs" / "replay.json").write_text(json.dumps(replay, separators=(",", ":")) + "\n")
    (ROOT / "docs" / "results.json").write_text(json.dumps(report, indent=2) + "\n")
    keys = ("by_mode", "importance", "drift_train_to_test", "calibration", "tool_change")
    print(json.dumps({k: report[k] for k in keys}, indent=1))


if __name__ == "__main__":
    main()
