"""Self-contained HTML report with plots for each channel."""

import base64
import html
import io
from datetime import datetime
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # render to files, no window
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from .drift import allan_deviation, linear_drift  # noqa: E402
from .outliers import outlier_mask  # noqa: E402
from .stats import channel_stats  # noqa: E402


def _png(fig) -> str:
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=110, bbox_inches="tight")
    plt.close(fig)
    return base64.b64encode(buf.getvalue()).decode("ascii")


def channel_figure(name: str, values: pd.Series, outliers: pd.Series | None) -> str:
    """Time series, histogram and Allan deviation side by side, as base64 PNG."""
    fig, (ax_t, ax_h, ax_a) = plt.subplots(1, 3, figsize=(13, 3.4))

    ax_t.plot(values.index, values.to_numpy(), lw=0.8)
    if outliers is not None and outliers.any():
        ax_t.scatter(values.index[outliers], values[outliers], color="red", s=14, zorder=3, label="outlier")
        ax_t.legend(loc="best", fontsize=8)
    ax_t.set_title("time series")
    ax_t.set_xlabel(values.index.name or "sample")

    kept = values[~outliers] if outliers is not None else values
    ax_h.hist(kept.dropna(), bins=40)
    ax_h.set_title("histogram" + (" (without outliers)" if outliers is not None else ""))

    adev = allan_deviation(kept.to_numpy())
    if adev:
        ax_a.loglog(list(adev), list(adev.values()), marker="o")
    ax_a.set_title("Allan deviation")
    ax_a.set_xlabel("block size (samples)")

    fig.suptitle(name, y=1.04, fontweight="bold")
    return _png(fig)


def build_report(df: pd.DataFrame, source: str, outlier_method: str | None = None) -> str:
    has_time = pd.api.types.is_numeric_dtype(df.index) and df.index.name is not None
    parts = [
        "<!DOCTYPE html><html><head><meta charset='utf-8'>",
        f"<title>Measurement report - {html.escape(source)}</title>",
        "<style>body{font-family:sans-serif;max-width:1100px;margin:2em auto;color:#222}"
        "table{border-collapse:collapse}td,th{border:1px solid #ccc;padding:4px 10px;text-align:right}"
        "th:first-child,td:first-child{text-align:left}img{max-width:100%}</style></head><body>",
        f"<h1>Measurement report</h1><p>Source: <code>{html.escape(source)}</code><br>"
        f"Generated {datetime.now():%Y-%m-%d %H:%M}"
        + (f" &middot; outliers: {outlier_method}" if outlier_method else "") + "</p>",
        "<table><tr><th>channel</th><th>n</th><th>mean</th><th>std</th><th>min</th><th>max</th>"
        + ("<th>outliers</th>" if outlier_method else "")
        + ("<th>drift /s</th>" if has_time else "") + "</tr>",
    ]
    figures = []
    for col in df.columns:
        values = df[col]
        mask = outlier_mask(values, outlier_method) if outlier_method else None
        s = channel_stats(str(col), values[~mask] if mask is not None else values)
        cells = [html.escape(str(col)), str(s.count)] + [f"{x:.4f}" for x in (s.mean, s.std, s.minimum, s.maximum)]
        if mask is not None:
            cells.append(str(int(mask.sum())))
        if has_time:
            cells.append(f"{linear_drift(str(col), values).rate_per_s:.6f}")
        parts.append("<tr>" + "".join(f"<td>{c}</td>" for c in cells) + "</tr>")
        figures.append(f"<h2>{html.escape(str(col))}</h2><img src='data:image/png;base64,"
                       f"{channel_figure(str(col), values, mask)}'>")
    parts.append("</table>")
    parts.extend(figures)
    parts.append("</body></html>")
    return "\n".join(parts)


def write_report(df: pd.DataFrame, source: str, out: str | Path, outlier_method: str | None = None) -> Path:
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(build_report(df, source, outlier_method), encoding="utf-8")
    return out
