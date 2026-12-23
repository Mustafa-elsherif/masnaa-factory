import numpy as np
import pytest
from sklearn.ensemble import HistGradientBoostingClassifier

from masnaa import trees


@pytest.fixture(scope="module")
def fitted():
    rng = np.random.default_rng(0)
    x = rng.normal(size=(800, 4))
    y = (x[:, 0] + x[:, 1] ** 2 > 1).astype(int)
    model = HistGradientBoostingClassifier(max_iter=40, random_state=0).fit(x, y)
    return model, x


def test_exported_trees_give_the_same_scores(fitted):
    model, x = fitted
    payload = trees.check(trees.export(model, ("a", "b", "c", "d")))
    assert np.allclose(trees.score(payload, x[:100]), model.decision_function(x[:100]), atol=1e-6)


def test_missing_values_follow_the_learned_side(fitted):
    model, x = fitted
    payload = trees.export(model, ("a", "b", "c", "d"))
    x = x[:20].copy()
    x[::2, 0] = np.nan
    assert np.allclose(trees.score(payload, x), model.decision_function(x), atol=1e-6)


@pytest.mark.parametrize("damage", ["loop", "outside", "length", "format"])
def test_damaged_files_are_refused(fitted, damage):
    payload = trees.export(fitted[0], ("a", "b", "c", "d"))
    tree = payload["trees"][0]
    if damage == "loop":
        tree["left"][0] = 0
    elif damage == "outside":
        tree["right"][0] = 10_000
    elif damage == "length":
        tree["value"].append(0.0)
    else:
        payload["format"] = "x"
    with pytest.raises(ValueError):
        trees.check(payload)
