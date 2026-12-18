"""Descriptive statistics for repeated measurements of one quantity."""

from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class ChannelStats:
    channel: str
    count: int
    mean: float
    std: float          # sample standard deviation (ddof=1): the repeatability
    minimum: float
    maximum: float
    cv_percent: float   # coefficient of variation: std relative to the mean

    @property
    def span(self) -> float:
        return self.maximum - self.minimum


def channel_stats(name: str, values: pd.Series) -> ChannelStats:
    """Summarize one channel, ignoring missing samples."""
    v = values.dropna().to_numpy(dtype=float)
    if v.size == 0:
        raise ValueError(f"channel {name!r} has no valid samples")

    mean = float(v.mean())
    std = float(v.std(ddof=1)) if v.size > 1 else 0.0
    cv = abs(std / mean) * 100 if mean != 0 else float("nan")
    return ChannelStats(
        channel=name,
        count=int(v.size),
        mean=mean,
        std=std,
        minimum=float(v.min()),
        maximum=float(v.max()),
        cv_percent=cv,
    )


def summarize(df: pd.DataFrame) -> list[ChannelStats]:
    """Statistics for every channel in a measurement table."""
    return [channel_stats(str(col), df[col]) for col in df.columns]


def format_table(rows: list[ChannelStats]) -> str:
    """Plain-text table for the terminal."""
    header = f"{'channel':<16}{'n':>6}{'mean':>12}{'std':>12}{'min':>12}{'max':>12}{'CV %':>8}"
    lines = [header, "-" * len(header)]
    for r in rows:
        cv = "n/a" if np.isnan(r.cv_percent) else f"{r.cv_percent:.2f}"
        lines.append(
            f"{r.channel:<16}{r.count:>6}{r.mean:>12.4f}{r.std:>12.4f}"
            f"{r.minimum:>12.4f}{r.maximum:>12.4f}{cv:>8}"
        )
    return "\n".join(lines)
