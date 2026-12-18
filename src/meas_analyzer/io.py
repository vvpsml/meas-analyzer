"""Loading measurement logs.

Expected CSV format: one row per measurement, one column per channel.
An optional time column (default name "timestamp_s") holds seconds since the start.
"""

from pathlib import Path

import pandas as pd


def load_measurements(path: str | Path, time_column: str = "timestamp_s") -> pd.DataFrame:
    """Load a CSV log and keep only numeric measurement channels.

    The time column, if present, becomes the index so it is not treated
    as a measurement channel.
    """
    df = pd.read_csv(path)
    if df.empty:
        raise ValueError(f"{path} has no rows")

    if time_column in df.columns:
        df = df.set_index(time_column)

    # a trailing comma in the header gives an all-empty "Unnamed" column
    numeric = df.select_dtypes(include="number").dropna(axis=1, how="all")
    if numeric.columns.empty:
        raise ValueError(f"{path} has no numeric channels")
    return numeric
