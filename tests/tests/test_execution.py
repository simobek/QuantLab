from dataclasses import FrozenInstanceError

import pandas as pd
import pytest

from quantlab.execution import ExecutionEngine
from quantlab.orders import Order, Fill, Side


class IntSubclass(int):
    pass


class TestExecutionEngine:

    @pytest.fixture
    def engine(self):
        return ExecutionEngine(
            slippage_bps=10,
            fixed_commission=1.0,
            commission_bps=5,
        )

    @pytest.fixture
    def buy_order(self):
        return Order(
            side=Side.BUY,
            quantity=100,
            submitted_at=pd.Timestamp("2025-01-06"),
        )

    @pytest.fixture
    def sell_order(self):
        return Order(
            side=Side.SELL,
            quantity=100,
            submitted_at=pd.Timestamp("2025-01-06"),
        )

    @pytest.fixture
    def execution_date(self):
        return pd.Timestamp("2025-01-07")

    # ==================================================
    # 1. Configuration
    # ==================================================

    def test_default_configuration(self):
        engine = ExecutionEngine()

        assert engine.slippage_bps == 0.0
        assert engine.fixed_commission == 0.0
        assert engine.commission_bps == 0.0

    @pytest.mark.parametrize(
        "value",
        [
            -1,
            float("nan"),
            float("inf"),
            float("-inf"),
            None,
            "10",
            True,
        ],
    )
    def test_invalid_slippage(self, value):
        with pytest.raises(ValueError):
            ExecutionEngine(slippage_bps=value)

    @pytest.mark.parametrize(
        "value",
        [
            -1,
            float("nan"),
            float("inf"),
            float("-inf"),
            None,
            "10",
            True,
        ],
    )
    def test_invalid_fixed_commission(self, value):
        with pytest.raises(ValueError):
            ExecutionEngine(fixed_commission=value)

    @pytest.mark.parametrize(
        "value",
        [
            -1,
            float("nan"),
            float("inf"),
            float("-inf"),
            None,
            "10",
            True,
        ],
    )
    def test_invalid_commission_bps(self, value):
        with pytest.raises(ValueError):
            ExecutionEngine(commission_bps=value)

    def test_slippage_upper_boundary(self):
        engine = ExecutionEngine(slippage_bps=9999)

        assert engine.slippage_bps == 9999

        assert engine.execution_price(
            Side.SELL, 100.0
        ) == pytest.approx(0.01)

        for value in [10_000, 10_001, 20_000]:
            with pytest.raises(ValueError):
                ExecutionEngine(slippage_bps=value)

    # ==================================================
    # 2. Financial calculations
    # ==================================================

    @pytest.mark.parametrize(
        "side", [Side.BUY, Side.SELL]
    )
    def test_zero_slippage(self, side):
        engine = ExecutionEngine()

        assert engine.execution_price(
            side, 100.0
        ) == pytest.approx(100.0)

    def test_zero_commission(self):
        engine = ExecutionEngine()

        assert engine.calculate_fee(
            quantity=100,
            price=50.0,
        ) == pytest.approx(0.0)

    def test_fixed_commission_only(self):
        engine = ExecutionEngine(
            fixed_commission=2.5
        )

        assert engine.calculate_fee(
            quantity=100,
            price=50.0,
        ) == pytest.approx(2.5)

        assert engine.calculate_fee(
            quantity=500,
            price=200.0,
        ) == pytest.approx(2.5)

    def test_proportional_commission_only(self):
        engine = ExecutionEngine(
            commission_bps=10
        )

        assert engine.calculate_fee(
            quantity=100,
            price=50.0,
        ) == pytest.approx(5.0)

    @pytest.mark.parametrize(
        "price",
        [
            0,
            -1,
            float("nan"),
            float("inf"),
            float("-inf"),
            None,
            "100",
            True,
        ],
    )
    def test_invalid_reference_price(self, engine, price):
        with pytest.raises(ValueError):
            engine.execution_price(Side.BUY, price)

        with pytest.raises(ValueError):
            engine.calculate_fee(100, price)

    @pytest.mark.parametrize(
        "side",
        ["BUY", "SELL", "INVALID", None, 1, True],
    )
    def test_invalid_side(self, engine, side):
        with pytest.raises(ValueError):
            engine.execution_price(side, 100.0)

    @pytest.mark.parametrize(
        "quantity",
        [
            0,
            -1,
            1.5,
            10.0,
            True,
            False,
            None,
            "100",
            float("nan"),
            float("inf"),
            IntSubclass(100),
        ],
    )
    def test_invalid_quantity(self, engine, quantity):
        with pytest.raises(ValueError):
            engine.calculate_fee(quantity, 100.0)

    def test_notional_overflow(self, engine):
        with pytest.raises(ValueError):
            engine.calculate_fee(
                quantity=10,
                price=1e308,
            )

    def test_quantity_conversion_overflow(self, engine):
        with pytest.raises(ValueError):
            engine.calculate_fee(
                quantity=10**400,
                price=100.0,
            )

    def test_execution_price_overflow(self):
        engine = ExecutionEngine(
            slippage_bps=9999
        )

        with pytest.raises(ValueError):
            engine.execution_price(
                side=Side.BUY,
                reference_price=1e308,
            )

    def test_fee_overflow(self):
        engine = ExecutionEngine(
            commission_bps=20_000
        )

        # Proportional commission overflow.
        with pytest.raises(ValueError):
            engine.calculate_fee(
                quantity=1,
                price=1e308,
            )

        # Overflow when adding two finite fees.
        engine = ExecutionEngine(
            fixed_commission=1e308,
            commission_bps=10_000,
        )

        with pytest.raises(ValueError):
            engine.calculate_fee(
                quantity=1,
                price=1e308,
            )

    # ==================================================
    # 3. Execution and temporal constraints
    # ==================================================

    def test_execute_buy(
        self, engine, buy_order, execution_date
    ):
        fill = engine.execute(
            order=buy_order,
            reference_price=100.0,
            executed_at=execution_date,
        )

        assert isinstance(fill, Fill)
        assert fill.side == Side.BUY
        assert fill.quantity == 100
        assert fill.price == pytest.approx(100.1)
        assert fill.fee == pytest.approx(6.005)
        assert fill.executed_at == execution_date

    def test_execute_sell(
        self, engine, sell_order, execution_date
    ):
        fill = engine.execute(
            order=sell_order,
            reference_price=100.0,
            executed_at=execution_date,
        )

        assert isinstance(fill, Fill)
        assert fill.side == Side.SELL
        assert fill.quantity == 100
        assert fill.price == pytest.approx(99.9)
        assert fill.fee == pytest.approx(5.995)
        assert fill.executed_at == execution_date

    def test_same_session_rejected(
        self, engine, buy_order
    ):
        with pytest.raises(ValueError):
            engine.execute(
                order=buy_order,
                reference_price=100.0,
                executed_at=pd.Timestamp("2025-01-06"),
            )

    def test_earlier_session_rejected(
        self, engine, buy_order
    ):
        with pytest.raises(ValueError):
            engine.execute(
                order=buy_order,
                reference_price=100.0,
                executed_at=pd.Timestamp("2025-01-03"),
            )

    def test_later_session_accepted(
        self, engine, buy_order
    ):
        executed_at = pd.Timestamp("2025-01-10")

        fill = engine.execute(
            order=buy_order,
            reference_price=100.0,
            executed_at=executed_at,
        )

        assert isinstance(fill, Fill)
        assert fill.executed_at == executed_at

    def test_weekend_gap_accepted(self, engine):
        order = Order(
            side=Side.BUY,
            quantity=100,
            submitted_at=pd.Timestamp("2025-01-03"),
        )

        executed_at = pd.Timestamp("2025-01-06")

        fill = engine.execute(
            order=order,
            reference_price=100.0,
            executed_at=executed_at,
        )

        assert fill.executed_at == executed_at

    @pytest.mark.parametrize(
        "timestamp",
        [
            None,
            pd.NaT,
            "2025-01-07",
            12345,
            pd.Timestamp("2025-01-07 14:30:00"),
            pd.Timestamp("2025-01-07", tz="UTC"),
        ],
    )
    def test_invalid_execution_timestamp(
        self, engine, buy_order, timestamp
    ):
        with pytest.raises(ValueError):
            engine.execute(
                order=buy_order,
                reference_price=100.0,
                executed_at=timestamp,
            )

    @pytest.mark.parametrize(
        "order",
        [None, {}, "BUY", 100, object()],
    )
    def test_invalid_order_type(
        self, engine, order, execution_date
    ):
        with pytest.raises(TypeError):
            engine.execute(
                order=order,
                reference_price=100.0,
                executed_at=execution_date,
            )

    @pytest.mark.parametrize(
        "attribute, value",
        [
            ("side", Side.SELL),
            ("quantity", 200),
            ("price", 200.0),
            ("fee", 50.0),
            ("executed_at", pd.Timestamp("2025-01-08")),
        ],
    )
    def test_fill_immutable(
        self,
        engine,
        buy_order,
        execution_date,
        attribute,
        value,
    ):
        fill = engine.execute(
            order=buy_order,
            reference_price=100.0,
            executed_at=execution_date,
        )

        with pytest.raises(FrozenInstanceError):
            setattr(fill, attribute, value)

    def test_order_unchanged(
        self, engine, buy_order, execution_date
    ):
        original_state = (
            buy_order.side,
            buy_order.quantity,
            buy_order.submitted_at,
        )

        engine.execute(
            order=buy_order,
            reference_price=100.0,
            executed_at=execution_date,
        )

        assert (
            buy_order.side,
            buy_order.quantity,
            buy_order.submitted_at,
        ) == original_state

    def test_deterministic_execution(
        self, engine, buy_order, execution_date
    ):
        first_fill = engine.execute(
            order=buy_order,
            reference_price=100.0,
            executed_at=execution_date,
        )

        second_fill = engine.execute(
            order=buy_order,
            reference_price=100.0,
            executed_at=execution_date,
        )

        assert first_fill == second_fill
        assert first_fill is not second_fill
