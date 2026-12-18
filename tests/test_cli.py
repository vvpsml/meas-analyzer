from meas_analyzer.cli import main


def test_cli_prints_table(tmp_path, capsys):
    f = tmp_path / "log.csv"
    rows = "".join(f"{i},1.0\n" for i in range(9)) + "9,9.0\n"
    f.write_text("timestamp_s,d\n" + rows)
    assert main([str(f), "--outliers", "mad"]) == 0
    out = capsys.readouterr().out
    assert "Without outliers" in out
    assert "d: 1" in out


def test_cli_missing_file_returns_error(tmp_path):
    assert main([str(tmp_path / "missing.csv")]) == 1


def test_cli_writes_report(tmp_path):
    f = tmp_path / "log.csv"
    f.write_text("timestamp_s,d\n" + "".join(f"{i},{1.0 + 0.01 * (i % 3)}\n" for i in range(20)))
    out = tmp_path / "r.html"
    assert main([str(f), "--report", str(out)]) == 0
    assert out.exists()


def test_cli_skips_drift_for_text_timestamps(tmp_path, capsys):
    f = tmp_path / "log.csv"
    f.write_text("timestamp_s,d\n2026-01-01 10:00,1.0\n2026-01-01 10:01,1.1\n")
    assert main([str(f)]) == 0
    assert "Drift" not in capsys.readouterr().out


def test_cli_too_few_samples_for_drift(tmp_path, capsys):
    f = tmp_path / "log.csv"
    f.write_text("timestamp_s,d\n0.0,1.0\n")
    assert main([str(f)]) == 1
    assert "at least 2 samples" in capsys.readouterr().err
