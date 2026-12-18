import numpy as np
import pandas as pd
import pytest

from meas_analyzer.outliers import iqr_mask, mad_mask, outlier_mask, robust_zscore


@pytest.fixture
def signal_with_spikes():
    rng = np.random.default_rng(1)
    v = pd.Series(rng.normal(100.0, 0.1, 200))
    v[[10, 50, 150]] = [103.0, 96.0, 101.5]
    return v


@pytest.mark.parametrize("method", ["iqr", "mad"])
def test_spikes_are_found(signal_with_spikes, method):
    mask = outlier_mask(signal_with_spikes, method)
    assert mask[[10, 50, 150]].all()
    assert mask.sum() <= 10  # a few false positives on clean noise are expected


def test_constant_signal_has_no_outliers():
    v = pd.Series([5.0] * 10)
    assert not iqr_mask(v).any()
    assert not mad_mask(v).any()
    assert (robust_zscore(v) == 0).all()


def test_missing_values_are_never_outliers():
    v = pd.Series([1.0] * 8 + [None, 50.0])
    mask = outlier_mask(v, "mad")
    assert not mask[8]
    assert mask[9]


def test_unknown_method_raises():
    with pytest.raises(ValueError):
        outlier_mask(pd.Series([1.0]), "nope")


def test_repeated_timestamps():
    v = pd.Series([1.0] * 8 + [None, 50.0], index=[0.0, 0.0, 1.0, 1.0, 2.0, 2.0, 3.0, 3.0, 4.0, 4.0])
    mask = outlier_mask(v, "mad")
    assert mask.tolist() == [False] * 9 + [True]
