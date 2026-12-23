# Model card

| | |
|---|---|
| Type | Gradient-boosted trees, 300 rounds, 15 leaves each |
| Inputs | Product type, air and process temperature, speed, torque, tool wear, and three derived values |
| Output | Probability that the run ends in a failure |
| Trained on | The first 7,000 of 10,000 synthetic runs |
| Alarm level | 12.6%, cheapest when a miss costs 10 inspections |

**Meant for:** learning and demonstrating predictive maintenance, and as a starting point for a model trained on a real line.

**Not meant for:** deciding that a real machine is safe to run.

**Data:** S. Matzka, *Explainable Artificial Intelligence for Predictive Maintenance Applications*, AI4I 2020, doi:10.1109/AI4I49448.2020.00023. Dataset CC BY 4.0, UCI Machine Learning Repository, doi:10.24432/C5HS5C.

**Known weaknesses:** tool wear failures, which it rarely catches; confidence below 1% is too low; untested on real sensors. See the [evaluation](evaluation.md).
