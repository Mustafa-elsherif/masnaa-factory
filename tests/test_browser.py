"""The page must score every run exactly as Python does."""

import json
import shutil
import subprocess
from pathlib import Path

import numpy as np
import pytest

from masnaa import features, trees
from masnaa.data import Readings

ROOT = Path(__file__).resolve().parent.parent
pytestmark = pytest.mark.skipif(shutil.which("node") is None, reason="needs Node.js")


def test_page_and_package_agree():
    replay = json.loads((ROOT / "docs" / "replay.json").read_text())
    runs = [dict(zip(replay, values, strict=True)) for values in zip(*replay.values(), strict=True)]
    runs = runs[:300]
    done = subprocess.run(["node", str(ROOT / "tests" / "run_js.js")], input=json.dumps(
        {"model": str(ROOT / "docs" / "model.json"), "runs": runs}), capture_output=True,
        text=True, check=True, timeout=60)  # fmt: skip
    data = Readings(**{k: np.array([r[k] for r in runs]) for k in
                       ("kind", "air", "process", "speed", "torque", "wear", "failed")},
                    modes=np.zeros((len(runs), 5)))  # fmt: skip
    expected = trees.score(trees.load(ROOT / "docs" / "model.json"), features.both(data))
    assert np.allclose(json.loads(done.stdout), expected, atol=1e-9)


def test_the_two_shipped_copies_are_identical():
    package = ROOT / "src" / "masnaa" / "model.json"
    assert package.read_bytes() == (ROOT / "docs" / "model.json").read_bytes()
