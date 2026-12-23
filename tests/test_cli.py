import json

import pytest

from masnaa.cli import main

GOOD = "type,air_k,process_k,speed_rpm,torque_nm,wear_min\n"


def run(tmp_path, body, *extra):
    path = tmp_path / "runs.csv"
    path.write_text(GOOD + body, encoding="utf-8")
    return main(["score", str(path), *extra])


def test_scores_and_reasons(tmp_path, capsys):
    # A healthy run, then one far past the overstrain limit.
    assert run(tmp_path, "M,300,310,1500,40,50\nL,300,310,1350,65,215\n", "--json") == 0
    healthy, worn = json.loads(capsys.readouterr().out)
    assert not healthy["alarm"] and worn["alarm"]
    assert worn["risk"] > 0.5 > healthy["risk"]
    assert worn["driven_by"] in {"wear", "torque"}


@pytest.mark.parametrize("body", ["", "X,300,310,1500,40,50\n", "M,a,310,1500,40,50\n",
                                  "M,300,310,1500,nan,50\n", "M,300,310,99999,40,50\n",
                                  "M,300\n"])  # fmt: skip
def test_bad_rows_name_the_problem(tmp_path, capsys, body):
    assert run(tmp_path, body) == 2
    assert "masnaa:" in capsys.readouterr().err


def test_drift_flags_a_changed_line(tmp_path, capsys):
    hot = "".join(f"L,330,345,{1400 + i},40,{i}\n" for i in range(200))
    assert run_drift(tmp_path, hot) == 1
    assert "changed" in capsys.readouterr().out


def run_drift(tmp_path, body):
    path = tmp_path / "runs.csv"
    path.write_text(GOOD + body, encoding="utf-8")
    return main(["drift", str(path)])


def test_the_example_file_raises_alarms(capsys):
    from pathlib import Path

    example = Path(__file__).resolve().parent.parent / "examples" / "line.csv"
    assert main(["score", str(example), "--json"]) == 0
    assert sum(r["alarm"] for r in json.loads(capsys.readouterr().out)) >= 3
