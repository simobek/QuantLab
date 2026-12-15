import pytest
import pandas as pd
import numpy as np

from quantlab.data import validate_ohlcv


@pytest.fixture
def valid_frame():
    return pd.DataFrame(
        {
            "open": [100, 103, 106],
            "high": [105, 108, 107],
            "low": [98, 101, 99],
            "close": [103, 106, 100],
            "volume": [1000, 1500, 2000],
        },
        index=pd.date_range("2026-12-01", periods=3),
    )


def test_valid_data(valid_frame):
    assert validate_ohlcv(valid_frame) is None


def test_empty_frame():
    with pytest.raises(ValueError):
        validate_ohlcv(pd.DataFrame())


def test_missing_column(valid_frame):
    frame = valid_frame.drop(columns=["volume"])

    with pytest.raises(ValueError):
        validate_ohlcv(frame)


def test_negative_price(valid_frame):
    valid_frame.loc[valid_frame.index[0], "open"] = -100

    with pytest.raises(ValueError):
        validate_ohlcv(valid_frame)


def test_zero_price(valid_frame):
    valid_frame.loc[valid_frame.index[0], "close"] = 0

    with pytest.raises(ValueError):
        validate_ohlcv(valid_frame)


def test_nan_price(valid_frame):
    valid_frame["open"] = valid_frame["open"].astype(float)
    valid_frame.loc[valid_frame.index[0], "open"] = np.nan

    with pytest.raises(ValueError):
        validate_ohlcv(valid_frame)


def test_invalid_high(valid_frame):
    valid_frame.loc[valid_frame.index[0], "high"] = 99

    with pytest.raises(ValueError):
        validate_ohlcv(valid_frame)


def test_negative_volume(valid_frame):
    valid_frame.loc[valid_frame.index[0], "volume"] = -500

    with pytest.raises(ValueError):
        validate_ohlcv(valid_frame)


def test_zero_volume(valid_frame):
    valid_frame.loc[valid_frame.index[0], "volume"] = 0

    assert validate_ohlcv(valid_frame) is None


def test_no_mutation(valid_frame):
    original = valid_frame.copy(deep=True)

    validate_ohlcv(valid_frame)

    pd.testing.assert_frame_equal(valid_frame, original)


def test_invalid_input_type():
    with pytest.raises(TypeError, match="Input must be"):
        validate_ohlcv(42)