import numpy as np

from masnaa.evaluate import at_threshold, bootstrap, choose_threshold


def test_expensive_misses_lower_the_alarm_level():
    prob = np.array([0.1, 0.2, 0.3, 0.4, 0.9])
    failed = np.array([0, 1, 0, 0, 1])
    assert choose_threshold(prob, failed, miss=1, alarm=1) == 0.9
    assert choose_threshold(prob, failed, miss=50, alarm=1) == 0.2


def test_counts():
    result = at_threshold(np.array([0.1, 0.6, 0.7]), np.array([1, 1, 0]), 0.5)
    assert result == {"failures": 2, "caught": 1, "missed": 1, "false_alarms": 1,
                      "alarms_per_1000_runs": 666.7}  # fmt: skip


def test_interval_contains_a_perfect_score():
    prob = np.r_[np.zeros(90), np.ones(10)]
    assert bootstrap(prob, (prob > 0.5).astype(int), rounds=200) == (1.0, 1.0)
