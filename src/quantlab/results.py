"""Structured backtest outputs."""
from dataclasses import dataclass
import pandas as pd
from .orders import Order, Fill


@dataclass(frozen=True)
class RejectedOrder:
    order: Order
    rejected_at: pd.Timestamp
    reason: str


@dataclass(frozen=True)
class BacktestResult:
    equity_curve: pd.DataFrame
    fills: tuple[Fill, ...]
    rejected_orders: tuple[RejectedOrder, ...]
    pending_orders: tuple[Order, ...]
