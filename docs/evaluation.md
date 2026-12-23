# Evaluation

Raw numbers: [`results.json`](results.json). `python scripts/train.py` repeats them in about 12 seconds.

## Data and split

The [AI4I 2020 data](https://doi.org/10.24432/C5HS5C) by S. Matzka has 10,000 runs of a milling machine with 339 failures. It is **synthetic**, generated to resemble a real machine.

The runs are split by time: the first 7,000 for training, the next 1,500 for choosing the alarm level, the last 1,500 for the test. A random split would let the model learn from runs that happened after the ones it is judged on. The failure rate falls from 4.0% in training to 1.9% in the test, so the test is the harder setting.

## Results on the last 1,500 runs

A missed failure is assumed to cost as much as 10 inspections. The alarm level is the cheapest on the middle 1,500 runs.

| Model | Average precision | Caught of 29 | False alarms | Cost |
|---|---|---|---|---|
| Logistic regression, raw readings | 0.40 | 14 | 22 | 186 |
| Boosted trees, raw readings | 0.73 | 23 | 39 | 122 |
| **Boosted trees, raw and physics** | **0.79** (0.64 to 0.91) | 21 | 7 | 108 |
| The author's rules, three modes | not a score | 21 | 0 | 101 |

![Failures caught and missed by each model](results.png)

Adding power and strain, which an engineer would compute from torque, speed and wear, cuts false alarms from 39 to 7. With only 29 failures the interval is wide, and the raw-reading trees caught two more.

**The rules win.** They are the formulas that generated three of the failure modes, so they make no false alarms. The model learned the same boundaries from data within 7 cost units. On real machines no such rules exist, which is the reason for a model.

## By failure mode

| Mode | Failures | Caught |
|---|---|---|
| Overstrain | 17 | 17 |
| Power | 7 | 7 |
| Tool wear | 7 | 1 |
| Heat dissipation | 0 | – |
| Random | 0 | – |

A run can fail in two modes at once, so the column adds up to more than 29. Tool wear failures happen at a random point between about 200 and 240 minutes, and no reading predicts that point. A fixed tool-change limit was tried. The limit chosen on training runs, 225 minutes, would have cost more on the test runs (81) than no limit (70), because the test's tool failures came earlier.

## Confidence

![Stated risk against the share of runs that failed](calibration.png)

On the test, runs given more than 50% risk failed 95% of the time (20 of 21). Runs given under 1% failed 0.6% of the time, more often than the model's 0.06%. Most of these are tool wear failures.

## Drift

Air and process temperature moved far from their training range (stability index 4.8 and 2.3, where above 0.25 means changed). The temperatures follow a slow random walk. The model scores well anyway because it relies on power and strain, which did not move. `masnaa drift` runs this check on new readings.

## Limits

- Synthetic data. On a real line, sensors fail, readings are noisy, and failure records are incomplete.
- One split and one seed. 29 test failures give wide intervals.
- The cost ratio is an assumption. The page lets you change it.
