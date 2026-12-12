# What already exists

Inspected ALGT app.py, requirements, data/engine/strategy/metrics interfaces and module inventory.

| Brief requirement | Existing ALGT evidence | QuantLab status |
|---|---|---|
| Interactive dashboard | app.py, Streamlit/Plotly | Copied unchanged under legacy_algt |
| Data validation and local storage | algt/data.py, data_integrity.py | Reference available; provider is local Alpaca snapshots, not requested yfinance implementation |
| SMA/EMA/RSI/momentum/reversion families | algt/strategies.py, Backtrader classes | Reference available; requires new independent strategy interface |
| Cash/execution/cost/portfolio/risk utilities | algt/brokers.py, portfolio.py, risk_sizing.py, protective_stops.py | Legacy/reference; core uses Backtrader and includes CFD assumptions |
| Performance and trade metrics | algt/metrics.py, evaluation.py, trade_metrics.py | Partial overlap; not a claim all requested VaR/CVaR/Sortino metrics exist |
| Engine implemented from scratch | algt/engine.py imports Backtrader | NOT present as the requested complete stock multi-asset event-driven core |
| Independent accounting fixtures | Original Task6/research archives | Remain in ALGT, not copied as an integrated engine |
| ML baseline/RF/XGBoost and causal model integration | Not found in inspected application packages/dependencies | Planned, not implemented |
| yfinance source pipeline | Not in active requirements/data loader | Planned |
| Docker/GitHub Actions | No active root Docker/CI configuration identified | Planned |
| Formal research/provenance/preservation | Extensive original research archives | Retained in ALGT; do not copy performance claims as QuantLab results |

This is partial functional overlap, not a completed copy of the QuantLab brief. The code references help explain implementation choices; your new engine should be independently designed and tested. No original research files moved. No secrets, API files, .venv, caches or multi-gigabyte tick data copied. Only the four named daily ETF files are included, with original hashes and limitations.
