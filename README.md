# Masnaa · مصنع

Predicts machine failures early enough to plan the repair, and shows why.

[![ci](https://github.com/Mustafa-elsherif/masnaa-factory/actions/workflows/ci.yml/badge.svg)](https://github.com/Mustafa-elsherif/masnaa-factory/actions/workflows/ci.yml)
[![security](https://github.com/Mustafa-elsherif/masnaa-factory/actions/workflows/security.yml/badge.svg)](https://github.com/Mustafa-elsherif/masnaa-factory/actions/workflows/security.yml)
[![licence](https://img.shields.io/badge/licence-MIT-f4ee8a)](LICENSE)

A line monitor for milling machines. A model trained on earlier runs rates every new run's risk of failure, names the reading behind it, and raises an alarm when inspecting is cheaper than risking a breakdown. The page runs the model in your browser on 1,500 runs it never saw.

[**Open the line monitor**](https://mustafa-elsherif.github.io/masnaa-factory/) · [Evaluation](docs/evaluation.md) · [Model card](docs/model_card.md)

![The monitor over a real CNC mill: six machines with steel nameplates, the risk chart, the alarm dial and running totals](docs/images/monitor.webp)

*Masnaa* (مصنع) is Arabic for a factory. The monitor is glass laid over the shop floor itself: a photograph of a CNC mill cutting brass under coolant, out of focus behind the panels and sharp in the header. Each machine wears a steel nameplate, and a machine in alarm gets the yellow and black hazard band of a factory floor.

<p align="center"><img src="docs/images/phone.webp" width="300" alt="The monitor on a phone"></p>

## Results

On the last 1,500 runs, with a missed failure costing as much as 10 inspections:

![Failures caught, by kind. In later runs that it never saw. A run can fail in two ways at once, so the kinds add up to more than 29.](docs/diagrams/results.webp)

| | |
|---|---|
| Failures caught | 21 of 29 |
| False alarms | 7, about one per 200 runs |
| Overstrain and power failures | all 24 caught |
| Tool wear failures | 1 of 7 caught |
| Average precision | 0.79 (0.64 to 0.91) |

![Failures caught and missed by each model](docs/results.png)

The data is synthetic, and the formulas that produced three of the failure modes still do slightly better than the model. Tool wear failures happen at random and are rarely caught. The [evaluation](docs/evaluation.md) covers both, along with the temperatures that drifted far from their training range.

## Run it

```bash
git clone https://github.com/Mustafa-elsherif/masnaa-factory && cd masnaa-factory
pip install .
masnaa score examples/line.csv        # risk per run, and the reading behind each alarm
masnaa drift examples/line.csv        # has the line changed since training?
python -m http.server --directory docs 8000
```

`masnaa columns` prints the columns your own file needs. To retrain: `pip install -e ".[dev]"` and `python scripts/train.py`.

## How it works

![How it works. Readings: Speed, torque, temperatures and tool wear. Physics: Temperature gap, power and strain. Boosted trees: Trained on earlier runs only. Cost: Is looking cheaper than breaking down? (No: carry on). Alarm: With the reading that caused it.](docs/diagrams/how-it-works.webp)

| Step | File |
|---|---|
| Pinned, checked data, split by time | [`data.py`](src/masnaa/data.py) |
| Temperature gap, power and strain | [`features.py`](src/masnaa/features.py) |
| Boosted trees exported as checked JSON | [`trees.py`](src/masnaa/trees.py) |
| The same trees in the browser | [`masnaa.js`](docs/masnaa.js) |
| Alarm level chosen by cost | [`evaluate.py`](src/masnaa/evaluate.py) |
| Drift by reading | [`drift.py`](src/masnaa/drift.py) |

Design notes are in [architecture](docs/architecture.md), the data's origin in [DATA.md](docs/DATA.md), and intended use in the [model card](docs/model_card.md).

## بالعربية

مصنع لوحة مراقبة لخطوط التشغيل. يقدّر النموذج خطر تعطل كل تشغيلة، ويذكر القراءة التي رفعت الخطر، ويطلق تنبيها حين يكون الفحص أرخص من المخاطرة بالعطل. التقط 21 عطلا من 29 في تشغيلات لم يرها، مع 7 تنبيهات كاذبة فقط. البيانات اصطناعية، فلا يُعتمد عليه في آلة حقيقية قبل إعادة تدريبه على سجلاتها.

## Credits

Data: S. Matzka, AI4I 2020 Predictive Maintenance Dataset, UCI, CC BY 4.0. Code: MIT, Mustafa ElSherif.

Photograph: CNC milling by Impressionmanufacturer, CC BY-SA 4.0. Typeface: Barlow, SIL Open Font License. See [CREDITS.md](CREDITS.md).
