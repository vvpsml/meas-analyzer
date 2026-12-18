"""Generate a fake log of repeated distance measurements for trying the tool.

Simulates a sensor measuring a target at a fixed distance: Gaussian noise,
a slow thermal drift and a few spikes (outliers), like a real lab log.
"""

import argparse

import numpy as np
import pandas as pd


def generate(n: int = 500, rate_hz: float = 10.0, true_mm: float = 150.0, seed: int = 0) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    t = np.arange(n) / rate_hz
    drift = 0.002 * t                      # mm per second
    distance = true_mm + drift + rng.normal(0, 0.05, n)
    spikes = rng.choice(n, size=max(1, n // 100), replace=False)
    distance[spikes] += rng.normal(0, 1.0, spikes.size)
    velocity = rng.normal(0, 0.01, n)      # target is static, so ~0 mm/s
    return pd.DataFrame({"timestamp_s": t, "distance_mm": distance, "velocity_mm_s": velocity})


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("out", help="output CSV path")
    p.add_argument("-n", type=int, default=500)
    p.add_argument("--seed", type=int, default=0)
    a = p.parse_args()
    generate(a.n, seed=a.seed).to_csv(a.out, index=False, float_format="%.5f")
    print(f"wrote {a.n} samples to {a.out}")
