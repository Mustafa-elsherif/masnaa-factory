import numpy as np

from masnaa.drift import report, stability, verdict


def test_same_distribution_is_stable():
    rng = np.random.default_rng(0)
    assert stability(rng.normal(size=5000), rng.normal(size=5000)) < 0.02


def test_a_shift_is_noticed():
    rng = np.random.default_rng(1)
    assert verdict(stability(rng.normal(size=5000), rng.normal(1, 1, 5000))) == "changed"


def test_constant_readings_do_not_break():
    assert stability(np.ones(100), np.ones(50)) == 0.0


def test_report_names_each_reading():
    x = np.random.default_rng(2).normal(size=(500, 2))
    assert set(report(x, x, ("a", "b"))) == {"a", "b"}


def test_the_shipped_profile_gives_the_same_index():
    from masnaa.drift import against_profile, profile

    rng = np.random.default_rng(3)
    reference, current = rng.normal(size=(4000, 1)), rng.normal(0.5, 1, (2000, 1))
    stored = profile(reference, ("a",))
    direct = stability(reference[:, 0], current[:, 0])
    assert abs(against_profile(stored, current, ("a",))["a"]["index"] - direct) < 1e-3
