import numpy as np
import pandas as pd
import pytest

from meas_analyzer.drift import allan_deviation, linear_drift


def test_linear_drift_recovers_slope():
    t = np.arange(100) * 0.1
    v = pd.Series(5.0 + 0.02 * t, index=t)
    d = linear_drift("x", v)
    assert d.rate_per_s == pytest.approx(0.02)
    assert d.duration_s == pytest.approx(9.9)
    assert d.total == pytest.approx(0.02 * 9.9)


def test_drift_needs_two_samples():
    with pytest.raises(ValueError):
        linear_drift("x", pd.Series([1.0], index=[0.0]))


def test_allan_white_noise_falls_with_averaging():
    v = np.random.default_rng(0).normal(0, 1.0, 4096)
    adev = allan_deviation(v)
    assert adev[1] == pytest.approx(1.0, rel=0.1)
    assert adev[64] == pytest.approx(1 / 8, rel=0.35)   # 1 / sqrt(64)


def test_allan_rises_with_drift():
    t = np.arange(4096)
    v = np.random.default_rng(0).normal(0, 0.01, 4096) + 0.001 * t
    adev = allan_deviation(v)
    assert adev[256] > adev[4]


def test_allan_skips_too_large_blocks():
    assert allan_deviation(np.ones(10), [2, 8]) == {2: 0.0}
