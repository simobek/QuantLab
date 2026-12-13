import pandas as pd
import numpy as np
def validate_ohlcv(frame: pd.DataFrame) -> None:
    if not isinstance(frame, pd.DataFrame):
        raise TypeError("Input must be a DataFrame")

    if frame.empty:
        raise ValueError("DataFrame must not be empty")

    required_columns = ["open", "high", "low", "close", "volume"]
    missing = set(required_columns) - set(frame.columns)

    if missing:
        raise ValueError(f"Missing columns: {missing}")

    if not isinstance(frame.index, pd.DatetimeIndex):
        raise TypeError("Index must be a DatetimeIndex")

    if not frame.index.is_unique:
        raise ValueError("Index contains duplicate timestamps")

    if not frame.index.is_monotonic_increasing:
        raise ValueError("Timestamps must be chronologically ordered")
    price_columns = ["open", "high", "low", "close"]
    prices = frame[price_columns].to_numpy()
    if (prices<0).any():
        raise ValueError("Prices cannot be negative")
    if not np.isfinite(prices).all():
        raise ValueError("prices must not be infinite")
