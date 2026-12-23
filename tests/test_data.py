import math

import numpy as np
import pytest

from masnaa.data import DataError, read, split
from masnaa.features import NAMES, both, physics

HEADER = ("UDI,Product ID,Type,Air temperature [K],Process temperature [K],Rotational speed [rpm],"
          "Torque [Nm],Tool wear [min],Machine failure,TWF,HDF,PWF,OSF,RNF\n")  # fmt: skip


def test_reading_the_published_layout(tmp_path):
    path = tmp_path / "d.csv"
    path.write_text("\ufeff" + HEADER + "1,M1,M,298.1,308.6,1551,42.8,0,0,0,0,0,0,0\n"
                    "2,H2,H,298.2,308.7,1408,46.3,3,1,0,1,0,0,0\n")  # fmt: skip
    data = read(path)
    assert data.kind.tolist() == [1, 2]
    assert data.failed.tolist() == [0, 1] and data.modes[1].tolist() == [0, 1, 0, 0, 0]


def test_an_empty_file_is_refused(tmp_path):
    (tmp_path / "d.csv").write_text(HEADER)
    with pytest.raises(DataError):
        read(tmp_path / "d.csv")


def test_split_keeps_time_order(readings):
    a, b, c = split(readings, 1 / 6, 1 / 6)
    assert (len(a), len(b), len(c)) == (4, 1, 1)
    assert c.wear.tolist() == [0.0]


def test_physics(readings):
    gap, power, strain = physics(readings)[0]
    assert gap == 10.0
    assert power == pytest.approx(40 * 1500 * 2 * math.pi / 60)
    assert strain == 400.0
    assert both(readings).shape == (6, len(NAMES))
    assert np.isfinite(both(readings)).all()
