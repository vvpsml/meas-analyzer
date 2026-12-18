"""Command line entry point: meas-analyzer <file.csv>"""

import argparse
import sys

import pandas as pd

from .drift import format_drift, linear_drift
from .io import load_measurements
from .outliers import METHODS, outlier_mask
from .stats import format_table, summarize


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Summarize repeated measurements from a CSV log.")
    parser.add_argument("csv", help="measurement log (one column per channel)")
    parser.add_argument("--time-column", default="timestamp_s", help="name of the time column")
    parser.add_argument("--report", metavar="HTML", help="write an HTML report with plots")
    parser.add_argument("--outliers", choices=sorted(METHODS), help="also show statistics without outliers")
    args = parser.parse_args(argv)

    try:
        df = load_measurements(args.csv, time_column=args.time_column)
    except (OSError, ValueError) as err:
        print(f"error: {err}", file=sys.stderr)
        return 1

    try:
        return analyze(df, args)
    except (OSError, ValueError) as err:  # e.g. too few samples, report path not writable
        print(f"error: {err}", file=sys.stderr)
        return 1


def analyze(df: pd.DataFrame, args: argparse.Namespace) -> int:
    print(format_table(summarize(df)))

    if args.outliers:
        masks = {col: outlier_mask(df[col], args.outliers) for col in df.columns}
        clean = df.copy()
        for col, mask in masks.items():
            clean.loc[mask, col] = float("nan")
        counts = ", ".join(f"{col}: {int(m.sum())}" for col, m in masks.items())
        print(f"\nWithout outliers ({args.outliers}; removed {counts})")
        print(format_table(summarize(clean)))

    if df.index.name == args.time_column and pd.api.types.is_numeric_dtype(df.index):
        print("\nDrift (linear fit against time)")
        print(format_drift([linear_drift(str(c), df[c]) for c in df.columns]))

    if args.report:
        from .report import write_report  # matplotlib is slow to import, load only when needed

        out = write_report(df, args.csv, args.report, args.outliers)
        print(f"\nreport written to {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
