# Six-week plan — 8–12 hours/week, adjustable

| Week | Learn / build | Deliverable and acceptance | Suggested commit milestone | Interview question |
|---|---|---|---|---|
|1|OHLCV, simple/log returns, raw/adjusted prices; validate a local fixture|Reject invalid/duplicate/unordered bars; explain dividend versus price return|data-validation|Why does adjusting a price not create spendable dividend cash?|
|2|Signals, SMA/EMA/RSI; common causal strategy interface|Buy-and-hold and SMA signals; future-data perturbation tests|causal-signals|When is a close-based signal available?|
|3|Event order, cash, shares, fills, fees and slippage|One-asset engine; cash/equity conservation; next-open hand examples|minimal-engine|Why can an intrabar low fail to establish a stop fill?|
|4|Drawdowns, annualization, risk and benchmarks; shared-cash scheduling|Audited metrics and two-asset chronology; no accidental independent balances|accounting-and-risk|How does a peak-to-trough drawdown differ from a loss from initial capital?|
|5|Lagged features, labels, chronological splits; logistic baseline before RF/XGBoost|One small training-only experiment, locked validation/test rules and cost parity; optional complex models deferred|causal-ml-baseline|How can label overlap leak across splits?|
|6|Streamlit/Plotly, documentation, packaging, Docker and CI|Reproducible demo/tests; deployment checks; record unsuccessful experiments|reproducible-demo|Which assumptions make a backtest optimistic?|

This is a foundation schedule, not a promise to finish every item in the large brief in60hours. A correct core and explainable baseline take priority; XGBoost comparisons and optional extensions can move later. Dependencies: Python/testing, NumPy arrays/Pandas indexes, algebra/probability, logs/compounding, and basic Git. No optional C++/RL/distributed infrastructure before the core is reliable. Commit names are suggestions; no commits or remote repository created.
