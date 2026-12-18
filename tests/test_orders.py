import pytest
import pandas as pd

from dataclasses import FrozenInstanceError
from quantlab.orders import Order, Fill, Side


@pytest.fixture
def timestamp():
    return pd.Timestamp("2026-12-18")


def test_valid_order(timestamp):
    order = Order(Side.BUY, 100, timestamp)

    assert order.side == Side.BUY
    assert order.quantity == 100
    assert order.submitted_at == timestamp


def test_valid_fill(timestamp):
    fill = Fill(Side.BUY, 100, 114.0, 2.0, timestamp)

    assert fill.side == Side.BUY
    assert fill.quantity == 100
    assert fill.price == 114.0
    assert fill.fee == 2.0
    assert fill.executed_at == timestamp


def test_invalid_side(timestamp):
    with pytest.raises(ValueError):
        Order("buy", 100, timestamp)

    with pytest.raises(ValueError):
        Fill("buy", 100, 114.0, 2.0, timestamp)


def test_invalid_quantity(timestamp):
    with pytest.raises(ValueError):
        Order(Side.BUY, -100, timestamp)

    with pytest.raises(ValueError):
        Fill(Side.BUY, -100, 114.0, 2.0, timestamp)


def test_invalid_price(timestamp):
    with pytest.raises(ValueError):
        Fill(Side.BUY, 100, 0.0, 2.0, timestamp)


def test_invalid_fee(timestamp):
    with pytest.raises(ValueError):
        Fill(Side.BUY, 100, 114.0, -2.0, timestamp)


@pytest.mark.parametrize(
    "timestamp",
    [
        pd.NaT,
        pd.Timestamp("2026-12-18 09:30:00"),
        pd.Timestamp("2026-12-18", tz="UTC"),
    ],
)
def test_invalid_timestamp(timestamp):
    with pytest.raises(ValueError):
        Order(Side.BUY, 100, timestamp)

    with pytest.raises(ValueError):
        Fill(Side.BUY, 100, 114.0, 2.0, timestamp)


def test_order_is_frozen(timestamp):
    order = Order(Side.BUY, 100, timestamp)

    with pytest.raises(FrozenInstanceError):
        order.quantity = 200


def test_fill_is_frozen(timestamp):
    fill = Fill(Side.BUY, 100, 114.0, 2.0, timestamp)

    with pytest.raises(FrozenInstanceError):
        fill.price = 120.0

@pytest.mark.parametrize("side", ["buy", "sell", None, True, 1])
@pytest.mark.parametrize("kind", [Order, Fill])
def test_side_contract(kind, side, timestamp):
    args = (side, 1, timestamp) if kind is Order else (side, 1, 100, 0, timestamp)
    with pytest.raises(ValueError):
        kind(*args)


@pytest.mark.parametrize("quantity", [True, False, 0, 1.5, type("IntChild", (int,), {})(1)])
@pytest.mark.parametrize("kind", [Order, Fill])
def test_quantity_contract(kind, quantity, timestamp):
    args = (Side.BUY, quantity, timestamp) if kind is Order else (Side.BUY, quantity, 100, 0, timestamp)
    with pytest.raises(ValueError):
        kind(*args)


@pytest.mark.parametrize("field,value", [("price", True), ("price", float("nan")), ("price", 10**1000), ("fee", False), ("fee", float("inf"))])
def test_fill_financial_contract(field, value, timestamp):
    values = dict(side=Side.SELL, quantity=1, price=100, fee=0, executed_at=timestamp)
    values[field] = value
    with pytest.raises(ValueError):
        Fill(**values)


@pytest.mark.parametrize("kind", [Order, Fill])
def test_sell_records_and_all_fields_frozen(kind, timestamp):
    record = kind(Side.SELL, 1, timestamp) if kind is Order else kind(Side.SELL, 1, 100, 0, timestamp)
    for field in record.__dataclass_fields__:
        with pytest.raises(FrozenInstanceError):
            setattr(record, field, getattr(record, field))
