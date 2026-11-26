# order-flattener

Flatten a nested order JSON payload into one flat row per line item
(the Python version of a DataWeave `map` / `flatten` script).

## Install and check

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
mypy src tests
pytest
```

## Run

```bash
flatten-order data/order.json out.json
```
