import pandas as pd

frame = pd.DataFrame(
    {
        "open":   [100, 103, 106],
        "high":   [105, 108, 107],
        "low":    [98, 101, 99],
        "close":  [103, 106, 100],
        "volume": [1000, 1500, 2000],
    },
    index=pd.date_range("2026-12-01", periods=3)

)
