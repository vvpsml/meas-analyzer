import pytest

from meas_analyzer.io import load_measurements


def test_time_column_becomes_index(tmp_path):
    f = tmp_path / "log.csv"
    f.write_text("timestamp_s,distance_mm,note\n0.0,150.1,ok\n0.1,150.2,ok\n")
    df = load_measurements(f)
    assert list(df.columns) == ["distance_mm"]  # text column dropped
    assert df.index.name == "timestamp_s"


def test_empty_file_raises(tmp_path):
    f = tmp_path / "empty.csv"
    f.write_text("timestamp_s,distance_mm\n")
    with pytest.raises(ValueError):
        load_measurements(f)


def test_empty_columns_are_dropped(tmp_path):
    f = tmp_path / "log.csv"
    f.write_text("timestamp_s,distance_mm,\n0.0,150.1,\n0.1,150.2,\n")
    df = load_measurements(f)
    assert list(df.columns) == ["distance_mm"]
