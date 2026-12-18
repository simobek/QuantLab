import math

from quantlab.validation import (
    validate_cash,
    validate_quantity,
    validate_price,
    validate_fee,
)


def _finite_result(value: float) -> float:
    """Reject unrepresentable arithmetic results, including signed P&L."""
    try:
        finite = math.isfinite(value)
    except OverflowError as error:
        raise ValueError("Portfolio arithmetic overflow") from error
    if not finite:
        raise ValueError("Portfolio arithmetic must remain finite")
    return value


class Portfolio:
    def __init__(self, initial_cash: float) -> None:
        validate_cash(initial_cash)
        self.initial_cash = initial_cash
        self.cash = initial_cash
        self.quantity = 0
        self.average_cost = 0.0
        self.realized_pnl = 0.0
        self.total_fees = 0.0

    def buy(self, quantity: int, price: float, fee: float = 0.0) -> None:
        validate_quantity(quantity)
        validate_price(price)
        validate_fee(fee)
        try:
            total_cost = _finite_result(quantity * price + fee)
            if total_cost > self.cash:
                raise ValueError("Insufficient cash")
            new_quantity = self.quantity + quantity
            new_average_cost = (
                self.quantity * self.average_cost + total_cost
            ) / new_quantity
            new_cash = self.cash - total_cost
            new_total_fees = self.total_fees + fee
        except OverflowError as error:
            raise ValueError("Portfolio arithmetic overflow") from error

        validate_cash(new_cash)
        validate_price(new_average_cost)
        validate_fee(new_total_fees)
        self.cash = new_cash
        self.quantity = new_quantity
        self.average_cost = new_average_cost
        self.total_fees = new_total_fees

    def sell(self, quantity: int, price: float, fee: float = 0.0) -> None:
        validate_quantity(quantity)
        validate_price(price)
        validate_fee(fee)
        if quantity > self.quantity:
            raise ValueError("Insufficient shares")
        try:
            proceeds = _finite_result(quantity * price - fee)
            cost_basis = _finite_result(quantity * self.average_cost)
            new_cash = self.cash + proceeds
            new_realized_pnl = _finite_result(
                self.realized_pnl + (proceeds - cost_basis)
            )
            new_quantity = self.quantity - quantity
            new_total_fees = self.total_fees + fee
        except OverflowError as error:
            raise ValueError("Portfolio arithmetic overflow") from error

        validate_cash(new_cash)
        validate_fee(new_total_fees)
        self.cash = new_cash
        self.quantity = new_quantity
        self.realized_pnl = new_realized_pnl
        self.total_fees = new_total_fees
        if new_quantity == 0:
            self.average_cost = 0.0

    def market_value(self, price: float) -> float:
        validate_price(price)
        try:
            return _finite_result(self.quantity * price)
        except OverflowError as error:
            raise ValueError("Portfolio arithmetic overflow") from error

    def equity(self, price: float) -> float:
        return _finite_result(self.cash + self.market_value(price))

    def unrealized_pnl(self, price: float) -> float:
        validate_price(price)
        try:
            return _finite_result(self.quantity * (price - self.average_cost))
        except OverflowError as error:
            raise ValueError("Portfolio arithmetic overflow") from error
