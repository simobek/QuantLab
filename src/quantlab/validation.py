import math
from numbers import Real

import pandas as pd


def validate_quantity(quantity: int) -> None:
    if type(quantity) is not int:
        raise ValueError("Quantity must be an integer")

    if quantity <= 0:
        raise ValueError("Quantity must be positive")


def _validate_finite_real(value: Real, name: str, *, positive: bool) -> None:
    message = f"{name} must be {'positive' if positive else 'nonnegative'} and finite"
    if isinstance(value, bool) or not isinstance(value, Real):
        raise ValueError(message)
    try:
        valid = math.isfinite(value) and (value > 0 if positive else value >= 0)
    except OverflowError as error:
        raise ValueError(message) from error
    if not valid:
        raise ValueError(message)


def validate_price(price: float) -> None:
    _validate_finite_real(price, "Price", positive=True)


def validate_fee(fee: float) -> None:
    _validate_finite_real(fee, "Fee", positive=False)


def validate_timestamp(timestamp: pd.Timestamp) -> None:
    if not isinstance(timestamp, pd.Timestamp) or pd.isna(timestamp):
        raise ValueError("Invalid timestamp")

    if timestamp.tz is not None:
        raise ValueError("Timestamp must be timezone-naive")

    if timestamp != timestamp.normalize():
        raise ValueError("Timestamp must represent a daily session")


def validate_cash(cash: float) -> None:
    _validate_finite_real(cash, "Cash", positive=False)
