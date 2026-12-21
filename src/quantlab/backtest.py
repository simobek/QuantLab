import pandas as pd

from .exceptions import OrderRejectedError
from .results import BacktestResult, RejectedOrder
from .data import validate_ohlcv
from .orders import Order, Fill
from .portfolio import Portfolio
from .execution import ExecutionEngine


class BacktestEngine:
    """Run next-session orders against a mutable injected portfolio.

    Independent runs require fresh Portfolio instances.
    """

    def __init__(
        self,
        portfolio: Portfolio,
        execution_engine: ExecutionEngine,
    ) -> None:
        self.portfolio = portfolio
        self.execution_engine = execution_engine
        self._has_run = False

    def run(
        self, data: pd.DataFrame, orders: list[Order]
    ) -> BacktestResult:
        """Run once; preflight failures do not consume the engine."""
        if self._has_run:
            raise RuntimeError(
                "BacktestEngine has already been used. "
                "Create a new engine with a fresh portfolio."
            )

        validate_ohlcv(data)

        orders_by_session = self._group_orders(data, orders)

        self._has_run = True



        pending_orders: list[Order] = []
        records: list[dict] = []
        fills: list[Fill] = []
        rejected: list[RejectedOrder] = []

        for timestamp, row in data.iterrows():

            opening_price = float(row["open"])
            closing_price = float(row["close"])

            # 1. Execute orders from the previous session.
            for order in pending_orders:

                fill = self.execution_engine.execute(
                    order=order,
                    reference_price=opening_price,
                    executed_at=timestamp,
                )

                try:
                    self._apply_fill(fill)
                except OrderRejectedError as error:
                    rejected.append(RejectedOrder(order, timestamp, str(error)))
                else:
                    fills.append(fill)

            # 2. Remove processed orders.
            pending_orders.clear()

            # 3. Record portfolio state at market close.
            records.append(
                {
                    "timestamp": timestamp,
                    "cash": self.portfolio.cash,
                    "quantity": self.portfolio.quantity,
                    "market_value": self.portfolio.market_value(
                        closing_price
                    ),
                    "equity": self.portfolio.equity(
                        closing_price
                    ),
                    "realized_pnl": self.portfolio.realized_pnl,
                    "unrealized_pnl": self.portfolio.unrealized_pnl(
                        closing_price
                    ),
                    "total_fees": self.portfolio.total_fees,
                }
            )

            # 4. Queue orders submitted during this session.
            pending_orders.extend(
                orders_by_session.get(timestamp, [])
            )

        result = pd.DataFrame(records).set_index("timestamp")
        result.index = data.index.copy()
        return BacktestResult(result, tuple(fills), tuple(rejected), tuple(pending_orders))

    @staticmethod
    def _group_orders(
        data: pd.DataFrame,
        orders: list[Order],
    ) -> dict[pd.Timestamp, list[Order]]:

        orders_by_session: dict[pd.Timestamp, list[Order]] = {}

        for order in orders:

            if not isinstance(order, Order):
                raise TypeError(
                    "Every supplied order must be an Order instance."
                )

            order.__post_init__()

            if order.submitted_at not in data.index:
                raise ValueError(
                    f"Order submission session {order.submitted_at} "
                    "does not exist in the market dataset."
                )

            orders_by_session.setdefault(
                order.submitted_at, []
            ).append(order)

        return orders_by_session

    def _apply_fill(self, fill: Fill) -> None:
        """Apply a fill; the run loop records expected rejections."""
        self.portfolio.apply_fill(fill)
