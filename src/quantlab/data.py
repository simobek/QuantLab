import pandas as pd
import numpy as np


def validate_ohlcv(frame: pd.DataFrame) -> None:
    """
    Validate an OHLCV DataFrame without modifying it.

    Requirements:
        - Nonempty DataFrame with unique columns.
        - Required OHLCV columns.
        - Unique, ordered, timezone-naive daily timestamps.
        - Real numeric values.
        - Finite, strictly positive prices.
        - Finite, nonnegative volume.
        - Consistent OHLC geometry.

    Returns:
        None if validation succeeds.

    Raises:
        TypeError: If input or data types are invalid.
        ValueError: If data violates validation rules.
    """

    # 1. Input validation
    if not isinstance(frame, pd.DataFrame):
        raise TypeError("Input must be a DataFrame")

    if frame.empty:
        raise ValueError("DataFrame must not be empty")

    # 2. Column validation
    if not frame.columns.is_unique:
        raise ValueError("DataFrame contains duplicate columns")

    required_columns = ["open", "high", "low", "close", "volume"]

    missing = set(required_columns) - set(frame.columns)

    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")

    # 3. Timestamp validation
    if not isinstance(frame.index, pd.DatetimeIndex):
        raise TypeError("Index must be a DatetimeIndex")

    if frame.index.hasnans:
        raise ValueError("Index contains missing timestamps")

    if not frame.index.is_unique:
        raise ValueError("Index contains duplicate timestamps")

    if not frame.index.is_monotonic_increasing:
        raise ValueError("Timestamps must be chronologically ordered")

    if frame.index.tz is not None:
        raise ValueError("Timestamps must be timezone-naive")

    if not (frame.index == frame.index.normalize()).all():
        raise ValueError("Daily timestamps must be at midnight")

    # 4. Data type validation
    for column in required_columns:
        dtype = frame[column].dtype

        if not (
            pd.api.types.is_integer_dtype(dtype)
            or pd.api.types.is_float_dtype(dtype)
        ):
            raise TypeError(
                f"Column '{column}' must contain real numeric values"
            )

    # 5. Price validation
    price_columns = ["open", "high", "low", "close"]

    prices = frame[price_columns].to_numpy(
        dtype=np.float64, na_value=np.nan
    )

    if not np.isfinite(prices).all():
        raise ValueError("Prices must not contain NaN or infinity")

    if (prices <= 0).any():
        raise ValueError("Prices must be strictly positive")

    # 6. Volume validation
    volumes = frame["volume"].to_numpy(
        dtype=np.float64, na_value=np.nan
    )

    if not np.isfinite(volumes).all():
        raise ValueError("Volume must not contain NaN or infinity")

    if (volumes < 0).any():
        raise ValueError("Volume must not be negative")

    # 7. OHLC geometry validation
    row_max = frame[["open", "close", "low"]].max(axis=1)
    row_min = frame[["open", "close", "high"]].min(axis=1)

    if (frame["high"] < row_max).any():
        raise ValueError("High must be >= open, close and low")

    if (frame["low"] > row_min).any():
        raise ValueError("Low must be <= open, close and high")