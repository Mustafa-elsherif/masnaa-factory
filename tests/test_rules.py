from masnaa.rules import predict


def test_each_rule_fires_on_its_own_run(readings):
    found = predict(readings)
    assert found.tolist() == [
        [False, False, False],
        [True, False, False],
        [False, True, False],
        [False, False, True],
        [False, False, False],
        [False, False, False],
    ]
