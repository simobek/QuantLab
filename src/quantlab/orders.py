from dataclasses import dataclass
from enum import Enum

import pandas as pd

from quantlab.validation import (
    validate_quantity,
    validate_price,
    validate_fee,
    validate_timestamp,
)


class Side(Enum):
    SELL = "sell"
    BUY = "buy"


def validate_side(side: Side) -> None:
    if not isinstance(side, Side):
        raise ValueError("Invalid order side")


@dataclass(frozen=True)
class Order:
    side: Side
    quantity: int
    submitted_at: pd.Timestamp

    def __post_init__(self) -> None:
        validate_side(self.side)
        validate_quantity(self.quantity)
        validate_timestamp(self.submitted_at)


@dataclass(frozen=True)
class Fill:
    side: Side
    quantity: int
    price: float
    fee: float
    executed_at: pd.Timestamp

    def __post_init__(self) -> None:
        validate_side(self.side)
        validate_quantity(self.quantity)
        validate_price(self.price)
        validate_fee(self.fee)
        validate_timestamp(self.executed_at)