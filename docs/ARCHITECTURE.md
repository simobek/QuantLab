# Proposed learning architecture — not implemented

MarketData -> completed-bar event -> Strategy -> Signal -> sizing/Order -> ExecutionEngine -> Trade -> Portfolio -> equity/metrics -> dashboard.

Separate raw data and corporate-action metadata from analytical adjustments. A signal at completed bar t becomes eligible at the next declared event, never at an already-known t close. Portfolio owns cash/positions; execution owns order eligibility, fees, slippage and gap rules. Metrics consume immutable ledger/equity snapshots. Multiple assets require a shared chronological clock and common cash, not separate backtests added together.

MVP: one local validated daily stock/ETF dataset, long-only buy-and-hold and SMA, cash/share ledger, next-open market fills with explicit costs, benchmark and equity/drawdown, deterministic tests. No shorting/leverage, ML or paper trading in MVP. Limit orders, multi-asset scheduling, ML and realistic ambiguities arrive after accounting invariants. Preserve a genuinely future/uninspected final test period; old ALGT samples are already development data.

No framework engine is permitted inside src/quantlab. The Backtrader legacy app is an optional reference only. Do not prematurely create dozens of event classes or generalized plugin abstractions; implement the smallest reviewed vertical slice after the data exercise.
