# Roadmap

OHLCV validation, portfolio accounting and execution price/commission calculations are implemented. Session scheduling, strategies and the remaining milestones are pending.

| Milestone | Acceptance criteria |
|---|---|
| Data validation | Reject empty, invalid, duplicate or unordered OHLCV bars without mutating inputs. |
| Strategy interface | Implement buy-and-hold and SMA signals with checks for future-data leakage. |
| Execution and portfolio | Account for cash, shares, next-open fills, fees and slippage using deterministic fixtures. |
| Metrics and multiple assets | Verify equity, drawdowns, benchmark comparisons and shared-cash scheduling. |
| Model integration | Use lagged features, chronological splits and a baseline model with consistent execution costs. |
| Dashboard and delivery | Add a reproducible dashboard, packaging, CI and container support. |
