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


## Financial rejections and backtesting

FinancialRejection inherits ValueError for compatibility. InsufficientCashError covers unaffordable purchases (including fees) and sale fees exhausting cash; InsufficientPositionError covers overselling. Messages include requested and available amounts. Ordinary validation and numerical failures remain nonfinancial and propagate. Portfolio computes and validates candidate state before mutation; existing accounting formulas are unchanged.

BacktestEngine validates the complete dataset and all orders before processing, preserves submission order within each session, executes pending orders at the next available session opening, records closing equity, then queues current-session orders. Final-session orders remain unexecuted. Only FinancialRejection from portfolio fill application is caught; the affected order is discarded without retry, and later orders continue. Execution errors, ordinary ValueError and programming errors propagate. Output retains the original session index. The injected Portfolio is mutable: independent simulations require fresh instances. Static supplied orders do not establish that a future strategy generated signals causally; strategy information control remains a separate responsibility.

Agent-assisted integration updated portfolio.py and backtest.py, created exceptions.py and exception/backtest tests, and extended portfolio tests. Baseline: 343 passed. Final full verbose regression run: 362 collected, 362 passed, 0 failed, 0 skipped. No lint, formatting, coverage or static-type tools are configured in pyproject.toml. Existing meaningful tests remain unchanged. Limitations: no rejection ledger, partial fills, fill deduplication, exchange-calendar enforcement, strategy engine or transactional rollback of an entire run after unexpected failures. Earlier completed fills remain applied if an unexpected later error propagates.

Relevant structure: src/quantlab/{exceptions,backtest,portfolio,execution,orders,validation,data}.py; tests/{test_exceptions,test_backtest,test_portfolio}.py alongside existing regression tests. The pre-existing results.py draft is outside this change.


## Structured results and lifecycle (current contract)

BacktestEngine.run now returns BacktestResult with equity_curve (the session-indexed DataFrame), fills, rejected_orders and pending_orders. The three record collections are tuples. RejectedOrder stores order, rejected_at and reason. Both result records are frozen dataclasses, but the contained DataFrame remains mutable. Access financial series through result.equity_curve.

OrderRejectedError(ValueError) is the rejection base. InsufficientCashError and InsufficientPositionError inherit it. FinancialRejection remains a compatibility alias; the simulation catches only OrderRejectedError around portfolio application. Only accepted fills are recorded; expected rejections record the original order, attempted session and message, and are not retried. Final-session orders are returned as pending, in submission order.

Each engine is single-use after validated simulation starts, including a run interrupted by unexpected errors. Dataset and complete order preflight occur before consuming the engine or mutating portfolio state. Preflight failures allow correction and retry. Subsequent runs after simulation starts raise RuntimeError. Fresh independent simulations require fresh engines and portfolios.

Checklist verification: 369 collected, 369 passed, 0 failed, 0 skipped using the complete verbose pytest suite. Added structured-output, rejection-audit, pending-order, single-use, preflight-retry and runtime-failure lifecycle coverage. Existing accounting assertions were retained and DataFrame access adapted to the explicitly requested return-type change. No automatic commit or push performed.
