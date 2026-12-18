"""Outlier detection for repeated measurements.

Two common rules:

- IQR (Tukey's fences): a sample is an outlier if it lies more than k * IQR
  below the first quartile or above the third quartile. k = 1.5 by default.
- Robust z-score: distance from the median in units of the MAD (median absolute
  deviation), scaled by 1.4826 so it matches the standard deviation for normal
  data. A sample is an outlier if |z| > threshold (3.5 by default).
  When more than half the samples are identical the MAD is zero; then the mean
  absolute deviation (scaled by 1.2533) is used instead.

Both use medians and quartiles, so a few large spikes do not hide themselves by
inflating the mean and standard deviation, as they would with a plain z-score.
"""

import numpy as np
import pandas as pd

MAD_TO_STD = 1.4826
MEANAD_TO_STD = 1.2533


def iqr_mask(values: pd.Series, k: float = 1.5) -> pd.Series:
    """True where the sample is outside Tukey's fences."""
    q1, q3 = values.quantile([0.25, 0.75])
    iqr = q3 - q1
    return (values < q1 - k * iqr) | (values > q3 + k * iqr)


def robust_zscore(values: pd.Series) -> pd.Series:
    median = values.median()
    deviation = (values - median).abs()
    scale = deviation.median() * MAD_TO_STD
    if scale == 0:
        scale = deviation.mean() * MEANAD_TO_STD
    if scale == 0:  # all samples identical
        return pd.Series(np.zeros(len(values)), index=values.index)
    return (values - median) / scale


def mad_mask(values: pd.Series, threshold: float = 3.5) -> pd.Series:
    """True where the robust z-score exceeds the threshold."""
    return robust_zscore(values).abs() > threshold


METHODS = {"iqr": iqr_mask, "mad": mad_mask}


def outlier_mask(values: pd.Series, method: str) -> pd.Series:
    if method not in METHODS:
        raise ValueError(f"unknown outlier method {method!r}, use one of {sorted(METHODS)}")
    valid = values.notna().to_numpy()
    mask = pd.Series(False, index=values.index)
    # assign by position: the time index can repeat when timestamps are coarse
    mask[valid] = METHODS[method](values[valid]).to_numpy()
    return mask
