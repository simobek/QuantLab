# Progress

## Initial repository findings

The working tree already contained student-supplied `validation.py`, `orders.py`, validator/order tests and a partially refactored portfolio. Inspection confirmed Side, Order and Fill already delegated to shared validators, and Order/Fill were frozen dataclasses. These files were not assumed to exist based on earlier proposals.

The baseline suite collected 119 tests: 117 passed, 2 failed, 0 skipped. The failing cases exposed missing `initial_cash` and a sale that left cash negative. Monetary validation duplicated finite-real checks and leaked OverflowError for oversized numerical conversions. Transactions mutated state without validating complete candidate results.

## Completed components

- OHLCV validation: existing implementation preserved; session compatibility now tested.
- Shared validation: exact native-int quantities, finite real prices/cash/fees, strict daily Timestamp contract.
- Order/Fill: existing fields, Side enum, post-init checks and frozen dataclass behavior preserved without unnecessary rewrites.
- Portfolio: shared input checks, restored initial capital, candidate-state buy/sell updates, finite result checks and validated market valuations.

## Files and attribution

Student-supplied code and meaningful assertions were retained. Agent-assisted work completed and hardened the refactor rather than claiming independent authorship of the whole project.

- `src/quantlab/validation.py`: updated the existing untracked draft with a private finite-real helper and consistent conversion-overflow errors.
- `src/quantlab/portfolio.py`: restored initial_cash; made buy/sell atomic; rejected invalid candidate balances, fee totals, cost basis and valuation arithmetic.
- `src/quantlab/orders.py`: inspected and retained; it already satisfies the requested dependency/interface design.
- `tests/test_validation.py`, `tests/test_orders.py`, `tests/test_portfolio.py`: preserved original tests and added parameterized domain, immutability, session-consistency, accounting, overflow and rollback coverage.
- `docs/PROGRESS.md`: created this checkpoint.
- `docs/ARCHITECTURE.md`: updated implemented boundaries and execution guidance.
- `README.md`: updated the implemented-component summary.

## Financial behavior

Fee formulas are preserved: buy fees enter acquisition cost; sell fees reduce net proceeds; cumulative fees are not deducted again from equity. The actual defect corrected is acceptance of a sale that makes cash negative. Rejected input or arithmetic now leaves state unchanged. Initial capital is retained for the accounting invariant. Nonfinite transaction results and valuations are explicitly rejected as ValueError.

## Verification

Command: `.venv/Scripts/python.exe -m pytest -v` (equivalent to `python -m pytest -v` in the activated environment).

Actual final result: 239 collected, 239 passed, 0 failed, 0 skipped, on Python 3.14.7. Existing meaningful assertions were not weakened. Tests include fee-inclusive exact spending, fee-induced insufficient cash, overselling, sale-fee cash exhaustion, reopening, monetary types/overflow, immutable records, timestamp rejection, accounting invariants and state preservation after rejection.

## Next component and limitations

ExecutionEngine is ready to be implemented by the student; no execution module was added. Reuse validators for nonnegative slippage/commission configuration, positive reference/fill prices, native order quantities and session timestamps. Execution-specific units, upper bounds and side-dependent slippage remain explicit business rules. Fill construction validates final execution data.

Execution must occur strictly after submission. The future scheduler must choose the next eligible trading session and limit strategy-visible data; timestamp checks alone do not prevent look-ahead bias. Remaining limitations include floating-point rounding, public mutable portfolio state, no exchange calendar or corporate-action accounting, and no execution/backtesting scheduler. See ARCHITECTURE.md for details.


## Execution integration repair

Subsequent student changes added ExecutionEngine, Portfolio.apply_fill and execution/fill tests. Agent-assisted repairs aligned execution and tests with Order.submitted_at and Fill.executed_at; no record field was renamed or alias introduced. Removed a duplicate import and a malformed, duplicated apply_fill definition that prevented test collection. Preserved existing financial assertions and calculations. Added end-to-end round-trip, commission/slippage accounting and rejected-session/fill rollback checks in tests/test_integration.py.

Verification: `.venv/Scripts/python.exe -m pytest -q --tb=short` collected 343 tests: 343 passed, 0 failed, 0 errors, 0 skipped. Updated README, architecture and roadmap to reflect implemented execution behavior. Execution still relies on caller-supplied reference prices and sessions; choosing the next eligible trading session and controlling strategy-visible information remain scheduler responsibilities. Fill deduplication is not implemented. These notes supersede the earlier pre-execution readiness checkpoint.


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
