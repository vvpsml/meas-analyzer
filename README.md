# meas-analyzer

Statistics and repeatability analysis for logs of repeated measurements.

In a lab you often measure the same thing hundreds of times (a distance, a velocity,
a voltage) to know how stable a sensor or a setup is. This tool reads those logs and
answers: how much does the value scatter, are there outliers, does it drift over time?

![tests](https://github.com/vvpsml/meas-analyzer/actions/workflows/tests.yml/badge.svg)

## Features

- Per-channel statistics: mean, standard deviation (repeatability), min, max, CV
- Outlier detection: IQR (Tukey's fences) or robust z-score (median and MAD)
- Drift: linear trend against time and Allan deviation
- Self-contained HTML report with time series, histogram and Allan plot

## Quick start

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows  (Linux/macOS: source .venv/bin/activate)
pip install -e ".[dev]"

python tools/generate_sample.py data/sample_distance.csv
meas-analyzer data/sample_distance.csv
meas-analyzer data/sample_distance.csv --outliers mad --report reports/sample.html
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
- [x] 2. Outlier detection (IQR and robust z-score), statistics with and without outliers
- [x] 3. Drift: linear trend over time, Allan deviation
- [x] 4. Plots (time series, histogram, Allan deviation) and an HTML report
- [x] 5. GitHub Actions running the tests on every push
- [ ] 6. Compare runs (before/after a setup change)
- [ ] 7. Overlapping Allan deviation with confidence intervals

## Reading the Allan plot

With white noise only, the curve falls as 1/sqrt(block size): averaging more
samples gives a better estimate. In the sample data it falls until about 32
samples and then rises again, because the simulated thermal drift starts to
dominate. That minimum is the best averaging window for this setup.

## Notes

- `std` is the sample standard deviation (ddof=1), the usual repeatability figure.
- CV % only makes sense for quantities far from zero (see `velocity_mm_s` above).
