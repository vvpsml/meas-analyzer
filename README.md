# meas-analyzer

Statistics and repeatability analysis for logs of repeated measurements.

In a lab you often measure the same thing hundreds of times (a distance, a velocity,
a voltage) to know how stable a sensor or a setup is. This tool reads those logs and
answers: how much does the value scatter, are there outliers, does it drift over time?

## Status

Milestone 1 of the roadmap below: load a CSV log and print per-channel statistics.

## Quick start

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows  (Linux/macOS: source .venv/bin/activate)
pip install -e ".[dev]"

python tools/generate_sample.py data/sample_distance.csv
meas-analyzer data/sample_distance.csv
pytest
```

Example output:

```
channel              n        mean         std         min         max    CV %
------------------------------------------------------------------------------
distance_mm        500    150.0500      0.0772    149.2258    150.6831    0.05
velocity_mm_s      500     -0.0007      0.0094     -0.0293      0.0249 1262.15
```

## Input format

CSV with one row per measurement and one column per channel. An optional
`timestamp_s` column (seconds since start) is used as time axis.

```
timestamp_s,distance_mm,velocity_mm_s
0.0,150.012,0.003
0.1,149.987,-0.008
```

## Roadmap

- [x] 1. Load CSV logs, per-channel statistics (mean, std, min, max, CV), CLI, tests
- [ ] 2. Outlier detection (IQR and z-score), statistics with and without outliers
- [ ] 3. Drift: linear trend over time, Allan deviation for long runs
- [ ] 4. Plots (time series, histogram) and an HTML report
- [ ] 5. Compare runs (before/after a setup change)
- [ ] 6. GitHub Actions running the tests on every push
- [ ] 7. Analyze gaze logs from the eye-tracking project

## Notes

- `std` is the sample standard deviation (ddof=1), the usual repeatability figure.
- CV % only makes sense for quantities far from zero (see `velocity_mm_s` above).
