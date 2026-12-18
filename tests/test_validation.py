import pytest
import pandas as pd

from quantlab.validation import (
    validate_quantity,
    validate_price,
    validate_fee,
    validate_timestamp,
    validate_cash,
)


@pytest.mark.parametrize("quantity", [1, 10, 100])
def test_valid_quantity(quantity):
    validate_quantity(quantity)


@pytest.mark.parametrize(
    "quantity",
    [0, -1, 1.5, 10.0, True, False, None, "10"]
)
def test_invalid_quantity(quantity):
    with pytest.raises(ValueError):
        validate_quantity(quantity)


@pytest.mark.parametrize("price", [0.01, 1, 100.5])
def test_valid_price(price):
    validate_price(price)


@pytest.mark.parametrize(
    "price",
    [
        0,
        -1,
        float("nan"),
        float("inf"),
        float("-inf"),
        True,
        None,
        "100",
    ],
)
def test_invalid_price(price):
    with pytest.raises(ValueError):
        validate_price(price)


@pytest.mark.parametrize("fee", [0, 0.0, 1, 2.5])
def test_valid_fee(fee):
    validate_fee(fee)


@pytest.mark.parametrize(
    "fee",
    [
        -1,
        float("nan"),
        float("inf"),
        float("-inf"),
        True,
        None,
        "10",
    ],
)
def test_invalid_fee(fee):
    with pytest.raises(ValueError):
        validate_fee(fee)


@pytest.mark.parametrize(
    "timestamp",
    [
        pd.Timestamp("2026-12-18"),
        pd.Timestamp("2026-12-18 00:00:00"),
    ],
)
def test_valid_timestamp(timestamp):
    validate_timestamp(timestamp)


@pytest.mark.parametrize(
    "timestamp",
    [
        pd.NaT,
        None,
        "2026-12-18",
        123,
        pd.Timestamp("2026-12-18 09:30:00"),
        pd.Timestamp("2026-12-18 00:00:01"),
        pd.Timestamp("2026-12-18", tz="UTC"),
        pd.Timestamp("2026-12-18", tz="America/New_York"),
    ],
)
def test_invalid_timestamp(timestamp):
    with pytest.raises(ValueError):
        validate_timestamp(timestamp)


@pytest.mark.parametrize("cash", [0, 100, 10000.5])
def test_valid_cash(cash):
    validate_cash(cash)


@pytest.mark.parametrize(
    "cash",
    [
        -1,
        float("nan"),
        float("inf"),
        float("-inf"),
        True,
        None,
        "10000",
    ],
)
def test_invalid_cash(cash):
    with pytest.raises(ValueError):
        validate_cash(cash)

from decimal import Decimal
from fractions import Fraction
import numpy as np


class IntegerSubclass(int):
    pass


@pytest.mark.parametrize("quantity", [IntegerSubclass(1), np.int64(1), 1.0])
def test_quantity_requires_native_integer(quantity):
    with pytest.raises(ValueError):
        validate_quantity(quantity)


@pytest.mark.parametrize("validator", [validate_price, validate_fee, validate_cash])
@pytest.mark.parametrize("value", [False, True, Decimal("1"), 1 + 0j, object(), 10**1000])
def test_monetary_type_and_conversion_rejection(validator, value):
    with pytest.raises(ValueError):
        validator(value)


@pytest.mark.parametrize("validator", [validate_price, validate_fee, validate_cash])
@pytest.mark.parametrize("value", [Fraction(1, 2), np.float64(1.5), np.int64(2)])
def test_supported_real_numbers(validator, value):
    validator(value)


def test_subsecond_session_rejected():
    with pytest.raises(ValueError):
        validate_timestamp(pd.Timestamp("2026-12-18 00:00:00.000000001"))


@pytest.mark.parametrize("timestamp", [pd.NaT, pd.Timestamp("2026-12-18", tz="UTC"), pd.Timestamp("2026-12-18 09:30"), pd.Timestamp("2026-12-18 00:00:00.000000001")])
def test_daily_contract_matches_ohlcv(timestamp):
    from quantlab.data import validate_ohlcv
    frame = pd.DataFrame(dict(open=[100], high=[105], low=[95], close=[101], volume=[10]), index=pd.DatetimeIndex([timestamp]))
    with pytest.raises(ValueError):
        validate_timestamp(timestamp)
    with pytest.raises(ValueError):
        validate_ohlcv(frame)
