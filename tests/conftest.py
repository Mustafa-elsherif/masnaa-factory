import numpy as np
import pytest

from masnaa.data import Readings


@pytest.fixture
def readings():
    """Six runs: healthy, heat, power, overstrain, tool wear, healthy."""
    return Readings(
        kind=np.array([0, 1, 2, 0, 1, 2]),
        air=np.array([300.0, 302.0, 300.0, 300.0, 300.0, 300.0]),
        process=np.array([310.0, 310.0, 310.0, 310.0, 310.0, 310.0]),
        speed=np.array([1500.0, 1300.0, 2900.0, 1400.0, 1500.0, 1500.0]),
        torque=np.array([40.0, 50.0, 10.0, 60.0, 40.0, 40.0]),
        wear=np.array([10.0, 20.0, 30.0, 200.0, 220.0, 0.0]),
        failed=np.array([0, 1, 1, 1, 1, 0]),
        modes=np.array([[0, 0, 0, 0, 0], [0, 1, 0, 0, 0], [0, 0, 1, 0, 0], [0, 0, 0, 1, 0],
                        [1, 0, 0, 0, 0], [0, 0, 0, 0, 0]]),
    )  # fmt: skip
