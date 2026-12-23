"""``masnaa score`` rates the runs in a CSV file and says which reading drives each risk."""

from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from importlib import resources
from pathlib import Path

import numpy as np

from . import drift, features, trees
from .data import TYPES, Readings

COLUMNS = ("type", "air_k", "process_k", "speed_rpm", "torque_nm", "wear_min")
TYPICAL = {"air": 300.0, "process": 310.0, "speed": 1500.0, "torque": 40.0, "wear": 100.0}
LIMITS = {"air_k": (200, 400), "process_k": (200, 500), "speed_rpm": (0, 20_000),
          "torque_nm": (0, 1000), "wear_min": (0, 5000)}  # fmt: skip


class InputError(ValueError):
    """A row cannot be scored. The message names the line and column."""


def parse(rows: list[dict[str, str]]) -> Readings:
    columns: dict[str, list[float]] = {c: [] for c in COLUMNS}
    for line, row in enumerate(rows, 2):
        for name in COLUMNS:
            text = (row.get(name) or "").strip()
            if name == "type":
                if text.upper() not in TYPES:
                    raise InputError(f"line {line}: type must be L, M or H, not {text!r}")
                columns[name].append(TYPES.index(text.upper()))
                continue
            try:
                value = float(text)
            except ValueError:
                raise InputError(f"line {line}: {name} is not a number") from None
            low, high = LIMITS[name]
            if not math.isfinite(value) or not low <= value <= high:
                raise InputError(f"line {line}: {name} of {value:g} is outside {low} to {high}")
            columns[name].append(value)
    n = len(rows)
    return Readings(
        kind=np.array(columns["type"], int), air=np.array(columns["air_k"]),
        process=np.array(columns["process_k"]), speed=np.array(columns["speed_rpm"]),
        torque=np.array(columns["torque_nm"]), wear=np.array(columns["wear_min"]),
        failed=np.zeros(n, int), modes=np.zeros((n, 5), int),
    )  # fmt: skip


def reasons(payload: dict, data: Readings) -> list[str]:
    """For each run, the reading whose return to a typical value lowers the risk most."""
    base = trees.score(payload, features.both(data))
    effects = []
    for name, typical in TYPICAL.items():
        calm = Readings(**{**data.__dict__, name: np.full(len(data), typical)})
        effects.append(base - trees.score(payload, features.both(calm)))
    best = np.argmax(np.stack(effects), axis=0)
    return [list(TYPICAL)[i] for i in best]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="masnaa", description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    score = commands.add_parser("score", help="rate runs from a CSV file")
    score.add_argument("file", type=Path)
    score.add_argument("--json", action="store_true")
    watch = commands.add_parser("drift", help="compare runs from a CSV file with the training runs")
    watch.add_argument("file", type=Path)
    commands.add_parser("columns", help="show the columns the file needs")
    args = parser.parse_args(argv)
    if args.action == "columns":
        print(",".join(COLUMNS))
        return 0
    try:
        with args.file.open(encoding="utf-8-sig", newline="") as file:
            rows = list(csv.DictReader(file))
        if not rows:
            raise InputError("the file has no runs")
        data = parse(rows)
    except (OSError, UnicodeDecodeError, InputError) as exc:
        print(f"masnaa: {exc}", file=sys.stderr)
        return 2
    if args.action == "drift":
        text = (resources.files("masnaa") / "profile.json").read_text(encoding="utf-8")
        result = drift.against_profile(json.loads(text), features.both(data), features.NAMES)
        for name, entry in result.items():
            print(f"{name:20} {entry['index']:8.3f}  {entry['verdict']}")
        return 1 if any(e["verdict"] == "changed" for e in result.values()) else 0
    with resources.as_file(resources.files("masnaa") / "model.json") as path:
        payload = trees.load(path)
    risk = 1 / (1 + np.exp(-trees.score(payload, features.both(data))))
    why = reasons(payload, data)
    results = [
        {
            "line": i,
            "risk": round(float(r), 4),
            "alarm": bool(r >= payload["threshold"]),
            "driven_by": w,
        }
        for i, (r, w) in enumerate(zip(risk, why, strict=True), 2)
    ]
    if args.json:
        print(json.dumps(results, indent=1))
    else:
        for r in results:
            flag = f"  ALARM, driven by {r['driven_by']}" if r["alarm"] else ""
            print(f"line {r['line']}: {r['risk']:.1%}{flag}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
