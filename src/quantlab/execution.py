import pandas as pd

from .orders import Order, Fill, Side, validate_side
from .validation import (
    validate_quantity,
    validate_price,
    validate_fee,
    validate_timestamp,
)


class ExecutionEngine:
    """Simulate order execution with slippage and commission."""

    def __init__(
        self,
        slippage_bps: float = 0.0,
        fixed_commission: float = 0.0,
        commission_bps: float = 0.0,
    ) -> None:
        """Initialize execution engine configuration."""

        validate_fee(slippage_bps)
        validate_fee(fixed_commission)
        validate_fee(commission_bps)

        if slippage_bps >= 10_000:
            raise ValueError(
                "Slippage must be less than 10,000 bps"
            )

        self.slippage_bps = float(slippage_bps)
        self.fixed_commission = float(fixed_commission)
        self.commission_bps = float(commission_bps)

    def execution_price(
        self,
        side: Side,
        reference_price: float,
    ) -> float:
        """Calculate execution price after adverse slippage."""

        validate_side(side)
        validate_price(reference_price)

        reference_price = float(reference_price)
        slippage_rate = self.slippage_bps / 10_000

        if side == Side.BUY:
            price = reference_price * (1 + slippage_rate)
        else:
            price = reference_price * (1 - slippage_rate)

        validate_price(price)

        return price

    def calculate_fee(
        self,
        quantity: int,
        price: float,
    ) -> float:
        """Calculate fixed and proportional commission."""

        validate_quantity(quantity)
        validate_price(price)

        commission_rate = self.commission_bps / 10_000

        try:
            notional = quantity * float(price)
        except OverflowError as exc:
            raise ValueError(
                "Notional exceeds the supported numeric range"
            ) from exc

        validate_price(notional)

        proportional_fee = notional * commission_rate

        fee = self.fixed_commission + proportional_fee

        validate_fee(fee)

        return fee

    def execute(
        self,
        order: Order,
        reference_price: float,
        executed_at: pd.Timestamp,
    ) -> Fill:
        """Execute an order and return an immutable Fill."""

        if not isinstance(order, Order):
            raise TypeError("Expected an Order instance")

        validate_timestamp(executed_at)

        if executed_at <= order.submitted_at:
            raise ValueError(
                "Execution must occur in a later session "
                "than order submission"
            )

        price = self.execution_price(
            side=order.side,
            reference_price=reference_price,
        )

        fee = self.calculate_fee(
            quantity=order.quantity,
            price=price,
        )

        return Fill(
            side=order.side,
            quantity=order.quantity,
            price=price,
            fee=fee,
            executed_at=executed_at,
        )
