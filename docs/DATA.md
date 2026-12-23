# Data

**Source.** S. Matzka, *AI4I 2020 Predictive Maintenance Dataset*, UCI Machine Learning Repository, doi:10.24432/C5HS5C, licensed CC BY 4.0.

**Copy used.** The UCI site cannot be reached from the build machine, so `scripts/train.py` downloads a copy kept on GitHub at a fixed commit and checks its SHA-256. Before pinning it, the copy was compared value by value with a second, independently published copy: all 10,000 runs agree on speed, torque, tool wear and failure.

**What it is.** 10,000 runs of a simulated milling machine. Air temperature follows a random walk around 300 K; process temperature follows the air plus 10 K; torque is normal around 40 Nm; three product variants add different tool wear. Failures come from five modes, four of them defined by fixed rules and one random.

**What is not in this repository.** The raw file. `docs/replay.json` holds the readings of the last 1,500 runs, which the page replays; that is a part of the dataset, shared under its licence with credit.
