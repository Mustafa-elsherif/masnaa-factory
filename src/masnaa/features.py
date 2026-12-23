"""Inputs for the models: the raw readings, and quantities an engineer would compute."""

from __future__ import annotations

import math

import numpy as np

from .data import Readings

RAW = ("type_m", "type_h", "air_k", "process_k", "speed_rpm", "torque_nm", "wear_min")
PHYSICS = ("temperature_gap_k", "power_w", "strain_nm_min")


def raw(data: Readings) -> np.ndarray:
    return np.column_stack([data.kind == 1, data.kind == 2, data.air, data.process, data.speed,
                            data.torque, data.wear]).astype(float)  # fmt: skip


def physics(data: Readings) -> np.ndarray:
    """Heat leaves through the gap between process and air; power is torque times angular speed."""
    omega = data.speed * 2 * math.pi / 60
    return np.column_stack([data.process - data.air, data.torque * omega, data.torque * data.wear])


def both(data: Readings) -> np.ndarray:
    return np.hstack([raw(data), physics(data)])


NAMES = RAW + PHYSICS
