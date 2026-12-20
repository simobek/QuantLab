"""Execution-to-portfolio accounting and rollback checks."""
import pandas as pd
import pytest

from quantlab.execution import ExecutionEngine
from quantlab.orders import Order, Side
from quantlab.portfolio import Portfolio


def test_execution_round_trip_accounting():
    engine = ExecutionEngine(slippage_bps=10, fixed_commission=1, commission_bps=5)
    portfolio = Portfolio(10000)
    for side, price, submitted, executed in [
        (Side.BUY, 100, "2025-01-03", "2025-01-06"),
        (Side.SELL, 110, "2025-01-06", "2025-01-07"),
    ]:
        order = Order(side, 10, pd.Timestamp(submitted))
        fill = engine.execute(order, price, pd.Timestamp(executed))
        portfolio.apply_fill(fill)
        assert portfolio.equity(price) == pytest.approx(
            portfolio.initial_cash + portfolio.realized_pnl + portfolio.unrealized_pnl(price)
        )
    assert portfolio.quantity == 0
    assert portfolio.average_cost == 0
    assert portfolio.total_fees == pytest.approx(3.04995)
    assert portfolio.realized_pnl == pytest.approx(94.85005)
    assert portfolio.cash == pytest.approx(10094.85005)


def test_rejected_executed_fill_preserves_portfolio():
    portfolio = Portfolio(100)
    order = Order(Side.BUY, 1, pd.Timestamp("2025-01-06"))
    fill = ExecutionEngine(fixed_commission=1).execute(order, 100, pd.Timestamp("2025-01-07"))
    before = vars(portfolio).copy()
    with pytest.raises(ValueError, match="Insufficient cash"):
        portfolio.apply_fill(fill)
    assert vars(portfolio) == before


@pytest.mark.parametrize("session", ["2025-01-03", "2025-01-06"])
def test_ineligible_session_leaves_portfolio_unchanged(session):
    portfolio = Portfolio(1000)
    before = vars(portfolio).copy()
    order = Order(Side.BUY, 1, pd.Timestamp("2025-01-06"))
    with pytest.raises(ValueError, match="later session"):
        fill = ExecutionEngine().execute(order, 100, pd.Timestamp(session))
        portfolio.apply_fill(fill)
    assert vars(portfolio) == before
