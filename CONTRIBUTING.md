# Contributing

```bash
pip install -e ".[dev]"
pytest                # the browser test also needs Node.js
ruff check . && ruff format --check .
python scripts/train.py && python scripts/plot_results.py
```

Choose settings on the middle 1,500 runs. The last 1,500 are for the report only. A changed model must still match in Python and in the page, which `tests/test_browser.py` checks.
