import numpy as np
import pandas as pd

from meas_analyzer.report import write_report


def test_report_has_table_and_plots(tmp_path):
    t = np.arange(200) * 0.1
    df = pd.DataFrame({"d": np.random.default_rng(0).normal(10, 0.1, 200)}, index=pd.Index(t, name="timestamp_s"))
    df.iloc[20, 0] = 20.0
    out = write_report(df, "test.csv", tmp_path / "r.html", outlier_method="mad")
    text = out.read_text(encoding="utf-8")
    assert "<table>" in text
    assert text.count("data:image/png;base64,") == 1
    assert "drift /s" in text
    assert "<td>1</td>" in text  # one outlier
