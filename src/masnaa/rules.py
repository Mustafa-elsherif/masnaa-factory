"""The failure rules stated by the dataset's author, used as a reference model.

The data is synthetic: four of the five failure modes are produced by these
rules. A model that scores far below them has missed physics; one that beats
them on random failures has found noise.
"""

from __future__ import annotations

import numpy as np

from .data import Readings
from .features import physics

OVERSTRAIN_LIMIT = np.array([11_000.0, 12_000.0, 13_000.0])  # Nm·min for L, M, H


def predict(data: Readings) -> np.ndarray:
    """Columns: heat dissipation, power, overstrain. Tool wear and random failures have no rule."""
    gap, power, strain = physics(data).T
    heat = (gap < 8.6) & (data.speed < 1380)
    power_out = (power < 3500) | (power > 9000)
    strain_out = strain > OVERSTRAIN_LIMIT[data.kind]
    return np.column_stack([heat, power_out, strain_out])
