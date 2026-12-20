import pandas as pd
import pytest

from quantlab.orders import Fill, Side
from quantlab.portfolio import Portfolio


class TestPortfolioApplyFill:

    @staticmethod
    def make_fill(
        side=Side.BUY,
        quantity=10,
        price=100.0,
        fee=2.0,
    ):
        return Fill(
            side=side,
            quantity=quantity,
            price=price,
            fee=fee,
            executed_at=pd.Timestamp("2025-01-06"),
        )

    @staticmethod
    def snapshot(portfolio):
        """Capture portfolio state for atomicity checks."""
        return vars(portfolio).copy()

    def test_apply_buy_fill(self):
        portfolio = Portfolio(initial_cash=10_000.0)

        fill = self.make_fill(
            side=Side.BUY,
            quantity=10,
            price=100.0,
            fee=2.0,
        )

        portfolio.apply_fill(fill)

        assert portfolio.cash == pytest.approx(8998.0)
        assert portfolio.quantity == 10
        assert portfolio.average_cost == pytest.approx(100.2)
        assert portfolio.realized_pnl == pytest.approx(0.0)
        assert portfolio.total_fees == pytest.approx(2.0)

    def test_apply_sell_fill(self):
        portfolio = Portfolio(initial_cash=10_000.0)
        portfolio.buy(10, 100.0, 2.0)

        fill = self.make_fill(
            side=Side.SELL,
            quantity=5,
            price=120.0,
            fee=2.0,
        )

        portfolio.apply_fill(fill)

        assert portfolio.cash == pytest.approx(9596.0)
        assert portfolio.quantity == 5
        assert portfolio.average_cost == pytest.approx(100.2)
        assert portfolio.realized_pnl == pytest.approx(97.0)
        assert portfolio.total_fees == pytest.approx(4.0)

    @pytest.mark.parametrize(
        "invalid_fill",
        [None, {}, [], "BUY", 123, object()],
    )
    def test_reject_invalid_fill_type(self, invalid_fill):
        portfolio = Portfolio(initial_cash=10_000.0)
        before = self.snapshot(portfolio)

        with pytest.raises(TypeError):
            portfolio.apply_fill(invalid_fill)

        assert self.snapshot(portfolio) == before

    def test_buy_fill_insufficient_cash(self):
        portfolio = Portfolio(initial_cash=100.0)

        fill = self.make_fill(
            side=Side.BUY,
            quantity=10,
            price=100.0,
            fee=2.0,
        )

        before = self.snapshot(portfolio)

        with pytest.raises(ValueError, match="Insufficient cash"):
            portfolio.apply_fill(fill)

        assert self.snapshot(portfolio) == before

    def test_sell_fill_insufficient_shares(self):
        portfolio = Portfolio(initial_cash=10_000.0)
        portfolio.buy(5, 100.0, 2.0)

        fill = self.make_fill(
            side=Side.SELL,
            quantity=10,
            price=120.0,
            fee=2.0,
        )

        before = self.snapshot(portfolio)

        with pytest.raises(ValueError, match="Insufficient shares"):
            portfolio.apply_fill(fill)

        assert self.snapshot(portfolio) == before

    def test_sell_fill_without_position(self):
        portfolio = Portfolio(initial_cash=10_000.0)

        fill = self.make_fill(side=Side.SELL)
        before = self.snapshot(portfolio)

        with pytest.raises(ValueError, match="Insufficient shares"):
            portfolio.apply_fill(fill)

        assert self.snapshot(portfolio) == before

    def test_full_liquidation(self):
        portfolio = Portfolio(initial_cash=10_000.0)
        portfolio.buy(10, 100.0, 2.0)

        fill = self.make_fill(
            side=Side.SELL,
            quantity=10,
            price=120.0,
            fee=2.0,
        )

        portfolio.apply_fill(fill)

        assert portfolio.quantity == 0
        assert portfolio.average_cost == 0.0
        assert portfolio.cash == pytest.approx(10_196.0)
        assert portfolio.realized_pnl == pytest.approx(196.0)
        assert portfolio.total_fees == pytest.approx(4.0)
        assert portfolio.unrealized_pnl(120.0) == 0.0

    def test_buy_fill_with_exact_available_cash(self):
        portfolio = Portfolio(initial_cash=1002.0)

        portfolio.apply_fill(self.make_fill())

        assert portfolio.cash == 0.0
        assert portfolio.quantity == 10
        assert portfolio.average_cost == pytest.approx(100.2)

    def test_zero_fee_fill(self):
        portfolio = Portfolio(initial_cash=10_000.0)

        fill = self.make_fill(fee=0.0)

        portfolio.apply_fill(fill)

        assert portfolio.cash == pytest.approx(9000.0)
        assert portfolio.quantity == 10
        assert portfolio.average_cost == pytest.approx(100.0)
        assert portfolio.total_fees == 0.0

    def test_multiple_sequential_fills(self):
        portfolio = Portfolio(initial_cash=10_000.0)

        fills = [
            self.make_fill(Side.BUY, 10, 100.0, 2.0),
            self.make_fill(Side.BUY, 10, 120.0, 2.0),
            self.make_fill(Side.SELL, 5, 130.0, 2.0),
        ]

        for fill in fills:
            portfolio.apply_fill(fill)

        assert portfolio.quantity == 15
        assert portfolio.cash == pytest.approx(8444.0)
        assert portfolio.average_cost == pytest.approx(110.2)
        assert portfolio.realized_pnl == pytest.approx(97.0)
        assert portfolio.total_fees == pytest.approx(6.0)

    def test_buy_fill_arithmetic_overflow(self):
        portfolio = Portfolio(initial_cash=1e308)

        fill = self.make_fill(
            side=Side.BUY,
            quantity=2,
            price=1e308,
            fee=0.0,
        )

        before = self.snapshot(portfolio)

        with pytest.raises(ValueError):
            portfolio.apply_fill(fill)

        assert self.snapshot(portfolio) == before

    def test_sell_fee_causing_negative_cash(self):
        portfolio = Portfolio(initial_cash=100.0)
        portfolio.buy(1, 100.0)

        fill = self.make_fill(
            side=Side.SELL,
            quantity=1,
            price=10.0,
            fee=20.0,
        )

        before = self.snapshot(portfolio)

        with pytest.raises(ValueError):
            portfolio.apply_fill(fill)

        assert self.snapshot(portfolio) == before

    def test_accounting_invariant(self):
        portfolio = Portfolio(initial_cash=10_000.0)

        fills = [
            self.make_fill(Side.BUY, 10, 100.0, 2.0),
            self.make_fill(Side.BUY, 10, 120.0, 2.0),
            self.make_fill(Side.SELL, 5, 130.0, 2.0),
        ]

        for fill in fills:
            portfolio.apply_fill(fill)

            for market_price in [80.0, 110.0, 140.0]:
                equity = portfolio.equity(market_price)

                total_pnl = (
                    portfolio.realized_pnl
                    + portfolio.unrealized_pnl(market_price)
                )

                assert equity - portfolio.initial_cash == (
                    pytest.approx(total_pnl, abs=1e-9)
                )

    def test_apply_fill_returns_none(self):
        portfolio = Portfolio(initial_cash=10_000.0)

        result = portfolio.apply_fill(self.make_fill())

        assert result is None