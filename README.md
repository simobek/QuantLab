# QuantLab

QuantLab is a Python project for a backtesting engine implemented from first principles.

The repository contains OHLCV and financial input validation, immutable order and fill records, portfolio accounting, execution with slippage and commission, and tests. Scheduling, strategies, data adapters, metrics and the dashboard are planned components.

## Installation

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe -m pytest -q
```

## Project structure

- `src/quantlab/`: Python package.
- `tests/`: package checks.
- `docs/ARCHITECTURE.md`: proposed component design.
- `docs/ROADMAP.md`: implementation milestones.
- `data/`: local datasets, excluded from version control.

Python 3.11 or newer is required. Core dependencies are NumPy and pandas. Optional extras provide data, model and dashboard dependencies.
