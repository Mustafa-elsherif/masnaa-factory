"""When to change the cutting tool: a policy the data can price, unlike a single alarm.

Tool wear failures happen at random somewhere between about 200 and 240
minutes of wear, so no reading warns of them run by run. A fixed change point
avoids them at the price of discarding tools with life left.
"""

from __future__ import annotations

import numpy as np

from .data import MODES, Readings


def tool_wear_failures(data: Readings) -> np.ndarray:
    return data.modes[:, MODES.index("TWF")] == 1


def policy_cost(data: Readings, limit: float, change: float, failure: float) -> dict:
    """Cost of changing every tool at ``limit`` minutes over the runs given.

    Runs above the limit are counted as runs that a planned change would have
    reached first. Their tool wear failures are avoided; each such run costs a
    change instead.
    """
    beyond = data.wear >= limit
    failures = tool_wear_failures(data)
    avoided = int(np.sum(failures & beyond))
    left = int(np.sum(failures & ~beyond))
    changes = int(np.sum(beyond))
    return {
        "limit_min": limit,
        "failures_left": left,
        "failures_avoided": avoided,
        "runs_needing_a_change": changes,
        "cost": changes * change + left * failure,
    }


def best_limit(data: Readings, change: float, failure: float) -> dict:
    limits = np.arange(150, 260, 5, dtype=float)
    return min((policy_cost(data, x, change, failure) for x in limits), key=lambda r: r["cost"])
