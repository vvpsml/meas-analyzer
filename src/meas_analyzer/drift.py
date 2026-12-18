"""Slow changes over time: linear drift and Allan deviation.

A sensor can be precise sample-to-sample and still wander over minutes
(temperature, warm-up). Two ways to see it:

- Linear drift: fit value = a + b * t by least squares. b is the drift rate
  in units per second, b * duration is how much the reading moved in the run.
- Allan deviation: split the run into blocks of m samples, average each
  block, and look at how much consecutive block averages differ:

      sigma(m) = sqrt( mean( (avg[k+1] - avg[k])^2 ) / 2 )

  For pure white noise it falls as 1/sqrt(m) (averaging helps). Where it stops
  falling and starts rising, drift dominates: averaging longer no longer helps.
"""

from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class Drift:
    channel: str
    rate_per_s: float
    total: float       # rate * duration of the run
    duration_s: float


def linear_drift(name: str, values: pd.Series) -> Drift:
    """Least-squares slope of the values against their time index (seconds)."""
    clean = values.dropna()
    if len(clean) < 2:
        raise ValueError(f"channel {name!r} needs at least 2 samples for drift")
    t = clean.index.to_numpy(dtype=float)
    slope, _intercept = np.polyfit(t, clean.to_numpy(dtype=float), 1)
    duration = float(t.max() - t.min())
    return Drift(channel=name, rate_per_s=float(slope), total=float(slope * duration), duration_s=duration)


def allan_deviation(values: np.ndarray, block_sizes: list[int] | None = None) -> dict[int, float]:
    """Non-overlapping Allan deviation for each block size (in samples).

    Block sizes default to powers of two that leave at least 2 blocks.
    """
    v = np.asarray(values, dtype=float)
    v = v[~np.isnan(v)]
    if block_sizes is None:
        block_sizes = [2**k for k in range(int(np.log2(len(v) // 2)) + 1)] if len(v) >= 2 else []
    result = {}
    for m in block_sizes:
        n_blocks = len(v) // m
        if n_blocks < 2:
            continue
        averages = v[: n_blocks * m].reshape(n_blocks, m).mean(axis=1)
        result[m] = float(np.sqrt(np.mean(np.diff(averages) ** 2) / 2))
    return result


def format_drift(rows: list[Drift]) -> str:
    header = f"{'channel':<16}{'rate /s':>14}{'total':>12}{'duration s':>12}"
    lines = [header, "-" * len(header)]
    for r in rows:
        lines.append(f"{r.channel:<16}{r.rate_per_s:>14.6f}{r.total:>12.4f}{r.duration_s:>12.1f}")
    return "\n".join(lines)
