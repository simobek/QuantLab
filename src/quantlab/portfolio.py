import math


class Portfolio:

    def __init__(self, initial_cash: float):
        if not math.isfinite(initial_cash) or initial_cash < 0:
            raise ValueError("Initial cash must be finite and non-negative")

        self.initial_cash = initial_cash
        self.cash = initial_cash
        self.quantity = 0
        self.average_cost = 0.0
        self.realized_pnl = 0.0

    def market_value(self, market_price: float) -> float:
        return self.quantity * market_price

    def equity(self, market_price: float) -> float:
        return self.cash + self.market_value(market_price)

    def unrealized_pnl(self, market_price: float) -> float:
        return self.quantity * (market_price - self.average_cost)

    def _validate_trade(self, quantity: int, price: float) -> None:
        if type(quantity) is not int or quantity <= 0:
            raise ValueError("Quantity must be a positive integer")

        if not math.isfinite(price) or price <= 0:
            raise ValueError("Price must be finite and positive")

    def buy(self, quantity: int, price: float) -> None:
        self._validate_trade(quantity, price)

        total_cost = quantity * price

        if total_cost > self.cash:
            raise ValueError("Insufficient cash")

        existing_cost = self.quantity * self.average_cost
        new_quantity = self.quantity + quantity

        self.average_cost = (
            existing_cost + total_cost
        ) / new_quantity

        self.quantity = new_quantity
        self.cash -= total_cost

    def sell(self, quantity: int, price: float) -> None:
        self._validate_trade(quantity, price)

        if quantity > self.quantity:
            raise ValueError("Insufficient shares")

        proceeds = quantity * price
        profit = quantity * (price - self.average_cost)

        self.realized_pnl += profit
        self.cash += proceeds
        self.quantity -= quantity

        if self.quantity == 0:
            self.average_cost = 0.0