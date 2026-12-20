# Architecture

QuantLab targets daily, single-asset, long-only backtesting. Implemented components are OHLCV validation, shared scalar validation, immutable Order/Fill records, portfolio accounting and execution with slippage/commission. Scheduling, strategy and reporting components remain planned.

## Dependencies

```text
orders.py    ---+
portfolio.py ---+--> validation.py
execution.py ---+
```

`validation.py` imports only standard-library numerical helpers and pandas. It has no dependency on orders, portfolio or execution. Side validation belongs to `orders.py`; cash and share availability checks belong to Portfolio.

## Input contracts

Quantities are strictly positive native Python integers: booleans and integer subclasses are rejected. Prices are strictly positive finite `numbers.Real` values. Cash and fees are nonnegative finite reals; booleans and unsupported numerical types are rejected. Monetary conversion overflow raises ValueError. Zero capital and zero fees are valid.

Order submission and fill timestamps must be pandas Timestamp instances, nonmissing, timezone-naive and exactly midnight. Midnight identifies a trading session; it is not a claim about wall-clock fill time. Inputs are rejected rather than converted or normalized. This matches the daily index contract in the OHLCV validator.

Order and Fill are frozen dataclasses whose post-init validation uses the shared module. They preserve their fields and constructor interfaces. A Fill alone cannot establish its relationship to a particular Order.

## Accounting

Portfolio owns cash, quantity, average acquisition cost, realized P&L and cumulative fees. Transactions validate inputs, calculate candidate state, validate candidates and only then commit. Failed transactions leave every field unchanged. Arithmetic overflow is rejected as ValueError, including nonfinite derived balances and valuations.

Buying fees are included in acquisition cost and cash spent. Selling fees reduce net proceeds and realized P&L. Full liquidation resets average cost; subsequent purchases establish a new cost basis. Cumulative fees are informational and must not be subtracted again from equity.

```text
equity = cash + quantity * market_price
unrealized_pnl = quantity * (market_price - average_cost)
equity ~= initial_cash + realized_pnl + unrealized_pnl
```

Floating-point accounting comparisons use tolerances. A fee exceeding sale proceeds is allowed only when available cash covers the difference. Insufficient cash/shares and invalid candidate balances reject the transaction.

## ExecutionEngine

ExecutionEngine accepts nonnegative slippage and commission parameters. Slippage must be below 10,000 basis points. Buy prices move upward and sell prices downward by the configured rate. Commission is a fixed fee plus a basis-point rate applied to the executed notional. Overflow and invalid final prices/fees are rejected.

The order session field is `submitted_at`; the fill session field is `executed_at`. `execute()` constructs immutable fills without modifying a portfolio. `Portfolio.apply_fill()` routes each fill through the existing atomic buy/sell methods. Applying the same fill twice is not deduplicated; the caller must control fill delivery.

Validation responsibilities:

- Validate nonnegative finite slippage and commission parameters with `validate_fee` where that scalar contract applies. Configuration units and any upper bounds require explicit execution-specific checks.
- Validate reference opening prices and final slippage-adjusted execution prices with `validate_price`.
- Reuse `validate_quantity` for order quantities and `validate_timestamp` for execution session identifiers.
- Construct Fill records so their post-init checks validate side, quantity, final price, commission and session again.
- Require `executed_at > order.submitted_at`. Same-session execution is ineligible under this model.

The backtesting scheduler must select the next eligible trading session from the available dataset/calendar, rather than adding one calendar day. It must also control which market information the strategy can see. Timestamp validation alone does not prevent look-ahead bias. Raw data and corporate-action metadata should remain separate from analytical adjustments.

## Current limitations

Python floating-point arithmetic is used; decimal currency quantization, exchange calendars, corporate-action accounting, shorting, multiple assets and order-to-fill scheduling are not implemented. Portfolio attributes remain publicly mutable, so direct caller mutation can bypass its transaction guarantees. This design assumes state changes go through buy/sell or apply_fill. Frozen records provide ordinary dataclass immutability, not protection against deliberate low-level mutation.
