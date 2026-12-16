import math
class Portfolio:

    def __init__(self, initial_cash: float):
        if not math.isfinite(initial_cash) or initial_cash<0:
            raise ValueError("Initial cash must be finite and non-negative")
        self.initial_cash = initial_cash
        self.cash = initial_cash
        self.quantity = 0
        self.average_cost = 0.0
        self.realized_pnl = 0.0

    def market_value(self, market_price: float) -> float:
        return self.quantity*market_price

    def equity(self, market_price: float) -> float:
        return self.cash+ self.market_value(market_price)


    def unrealized_pnl(self, market_price: float) -> float:
        return self.quantity * (market_price - self.average_cost)
