import math

import pandas as pd
import pytest

from meas_analyzer.stats import channel_stats, summarize


def test_known_values():
    s = channel_stats("d", pd.Series([1.0, 2.0, 3.0, 4.0]))
    assert s.count == 4
    assert s.mean == pytest.approx(2.5)
    assert s.std == pytest.approx(1.2909944, rel=1e-6)  # sample std
    assert s.span == pytest.approx(3.0)
    assert s.cv_percent == pytest.approx(51.6397, rel=1e-4)


def test_missing_samples_are_ignored():
    s = channel_stats("d", pd.Series([10.0, None, 10.0]))
    assert s.count == 2
    assert s.std == 0.0


def test_single_sample_has_zero_std():
    assert channel_stats("d", pd.Series([5.0])).std == 0.0


def test_zero_mean_gives_nan_cv():
    assert math.isnan(channel_stats("v", pd.Series([-1.0, 1.0])).cv_percent)


def test_empty_channel_raises():
    with pytest.raises(ValueError):
        channel_stats("d", pd.Series([None, None], dtype=float))


def test_summarize_all_channels():
    df = pd.DataFrame({"a": [1.0, 2.0], "b": [3.0, 3.0]})
    assert [r.channel for r in summarize(df)] == ["a", "b"]
