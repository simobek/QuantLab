# Proposed architecture

Implementation is pending.

MarketData -> completed-bar event -> Strategy -> Signal -> Order -> ExecutionEngine -> Trade -> Portfolio -> equity/metrics -> dashboard.

Raw prices and corporate-action metadata remain separate from analytical adjustments. A signal computed from completed bar t becomes eligible at the next declared event.

The portfolio owns cash and positions. Execution owns order eligibility, fees, slippage and gap rules. Metrics consume immutable ledger and equity snapshots. Multiple assets share a chronological clock and cash balance.

The initial scope covers one validated daily stock or ETF dataset, buy-and-hold and SMA signals, next-open market fills, explicit costs, benchmark comparisons and deterministic accounting checks. Richer order types and multiple assets follow once accounting invariants hold.
