"""Command line entry point: meas-analyzer <file.csv>"""

import argparse
import sys

from .io import load_measurements
from .stats import format_table, summarize


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Summarize repeated measurements from a CSV log.")
    parser.add_argument("csv", help="measurement log (one column per channel)")
    parser.add_argument("--time-column", default="timestamp_s", help="name of the time column")
    args = parser.parse_args(argv)

    try:
        df = load_measurements(args.csv, time_column=args.time_column)
    except (OSError, ValueError) as err:
        print(f"error: {err}", file=sys.stderr)
        return 1

    print(format_table(summarize(df)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
