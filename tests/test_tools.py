from masnaa.tools import best_limit, policy_cost


def test_a_limit_below_the_worn_run_avoids_its_failure(readings):
    # Run 5 failed from tool wear at 220 minutes.
    assert policy_cost(readings, 210, change=1, failure=10)["failures_avoided"] == 1
    assert policy_cost(readings, 230, change=1, failure=10)["failures_left"] == 1


def test_cheap_changes_favour_an_early_limit(readings):
    assert best_limit(readings, change=1, failure=100)["failures_left"] == 0
    assert best_limit(readings, change=100, failure=1)["runs_needing_a_change"] == 0
