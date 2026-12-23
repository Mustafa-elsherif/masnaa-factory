"""The AI4I 2020 milling data: download at a pinned commit, check, and read."""

from __future__ import annotations

import csv
import hashlib
import urllib.request
from dataclasses import dataclass
from pathlib import Path

import numpy as np

# A copy of the UCI file on GitHub, checked against a second independent copy.
URL = ("https://raw.githubusercontent.com/lingchenlijing/AI4I-2020-Predictive-Maintenance-Dataset/"
       "f1f51a553efffeada03684e23c7e7d2fb10f22b8/data/ai4i2020.csv")  # fmt: skip
SHA256 = "59db4f1d9c34c58136d89e5a006ec190dcea19e9dbea74f6b3b0c6f22a44d183"
MODES = ("TWF", "HDF", "PWF", "OSF", "RNF")
MODE_NAMES = {
    "TWF": "tool wear",
    "HDF": "heat dissipation",
    "PWF": "power",
    "OSF": "overstrain",
    "RNF": "random",
}
TYPES = ("L", "M", "H")


@dataclass(frozen=True)
class Readings:
    """One row per production run, in the order the runs happened."""

    kind: np.ndarray  # 0 low, 1 medium, 2 high quality variant
    air: np.ndarray  # K
    process: np.ndarray  # K
    speed: np.ndarray  # rpm
    torque: np.ndarray  # Nm
    wear: np.ndarray  # minutes
    failed: np.ndarray  # 0 or 1
    modes: np.ndarray  # (n, 5), one column per failure mode

    def __len__(self) -> int:
        return len(self.failed)

    def take(self, index: np.ndarray) -> Readings:
        return Readings(**{k: getattr(self, k)[index] for k in self.__dataclass_fields__})


class DataError(ValueError):
    """The file is not the published one."""


def fetch(target: Path) -> Path:
    if not target.exists():
        target.parent.mkdir(parents=True, exist_ok=True)
        partial = target.with_suffix(".part")
        urllib.request.urlretrieve(URL, partial)  # noqa: S310 - fixed https address
        partial.replace(target)
    if hashlib.sha256(target.read_bytes()).hexdigest() != SHA256:
        target.unlink()
        raise DataError("the downloaded file does not match the pinned checksum")
    return target


def read(path: Path) -> Readings:
    with path.open(encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))
    if not rows:
        raise DataError("the file has no rows")

    def column(name: str, kind=float) -> np.ndarray:
        return np.array([kind(r[name]) for r in rows])

    return Readings(
        kind=np.array([TYPES.index(r["Type"]) for r in rows]),
        air=column("Air temperature [K]"),
        process=column("Process temperature [K]"),
        speed=column("Rotational speed [rpm]"),
        torque=column("Torque [Nm]"),
        wear=column("Tool wear [min]"),
        failed=column("Machine failure", int),
        modes=np.stack([column(m, int) for m in MODES], 1),
    )


def split(data: Readings, valid: float = 0.15, test: float = 0.15):
    """Split by time: the model learns from earlier runs and is judged on later ones."""
    n = len(data)
    a, b = int(n * (1 - valid - test)), int(n * (1 - test))
    return data.take(np.arange(a)), data.take(np.arange(a, b)), data.take(np.arange(b, n))
