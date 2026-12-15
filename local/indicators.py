"""Compute SMA20, SMA50, RSI14 (Wilder) and MACD (12, 26, 9) from raw JSON Lines price files; write the reference CSV, sample CSV and charts used to validate the Glue job."""

from __future__ import annotations

import argparse
import json
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

SMA_WINDOWS = (20, 50)
RSI_PERIOD = 14
EMA_FAST = 12
EMA_SLOW = 26
SIGNAL_SPAN = 9
NUMERIC_COLUMNS = ["open", "high", "low", "close", "volume"]
OUTPUT_COLUMNS = ["ticker", "trade_date", "close", "sma_20", "sma_50", "rsi_14", "ema_12", "ema_26", "macd", "macd_signal", "macd_hist"]


def load_raw(raw_dir: Path, tickers: list[str] | None = None) -> pd.DataFrame:
    """Read every raw data.json under dt=/ticker= partitions into one frame."""
    records: list[dict[str, object]] = []
    for path in sorted(raw_dir.glob("dt=*/ticker=*/data.json")):
        dt = path.parent.parent.name.split("=", 1)[1]
        ticker = path.parent.name.split("=", 1)[1]
        if tickers and ticker not in tickers:
            continue
        with path.open(encoding="utf-8") as handle:
            for line in handle:
                text = line.strip()
                if not text:
                    continue
                row = json.loads(text)
                row["dt"] = dt
                row["ticker"] = ticker
                records.append(row)
    if not records:
        message = f"No raw files found under {raw_dir}"
        raise FileNotFoundError(message)
    frame = pd.DataFrame.from_records(records)
    for column in NUMERIC_COLUMNS:
        if column in frame.columns:
            frame[column] = pd.to_numeric(frame[column], errors="coerce")
    frame["trade_date"] = pd.to_datetime(frame["trade_date"])
    return frame


def deduplicate(frame: pd.DataFrame) -> pd.DataFrame:
    """Keep one row per ticker and trade_date, preferring the latest dt partition."""
    ordered = frame.sort_values(["ticker", "trade_date", "dt"])
    unique = ordered.drop_duplicates(subset=["ticker", "trade_date"], keep="last")
    return unique.reset_index(drop=True)


def wilder_average(values: np.ndarray, period: int) -> np.ndarray:
    """Return Wilder's smoothed average seeded with the simple mean of the first period changes."""
    result = np.full(len(values), np.nan)
    if len(values) <= period:
        return result
    result[period] = values[1 : period + 1].mean()
    for index in range(period + 1, len(values)):
        result[index] = (result[index - 1] * (period - 1) + values[index]) / period
    return result


def compute_rsi(close: pd.Series, period: int = RSI_PERIOD) -> pd.Series:
    """Compute RSI with Wilder smoothing; the first value appears at position period."""
    change = close.diff().to_numpy()
    gain = np.where(np.isnan(change), np.nan, np.maximum(change, 0.0))
    loss = np.where(np.isnan(change), np.nan, np.maximum(-change, 0.0))
    avg_gain = wilder_average(gain, period)
    avg_loss = wilder_average(loss, period)
    with np.errstate(divide="ignore", invalid="ignore"):
        rsi = 100.0 - 100.0 / (1.0 + avg_gain / avg_loss)
    rsi = np.where(avg_loss == 0.0, np.where(avg_gain == 0.0, 50.0, 100.0), rsi)
    rsi = np.where(np.isnan(avg_gain), np.nan, rsi)
    return pd.Series(rsi, index=close.index)


def compute_ema(series: pd.Series, span: int) -> pd.Series:
    """Compute EMA with alpha = 2 / (span + 1), seeded with the first value and defined from the span-th observation."""
    return series.ewm(span=span, adjust=False, min_periods=span).mean()


def indicators_for_ticker(group: pd.DataFrame) -> pd.DataFrame:
    """Compute all indicators for one ticker ordered by trade_date."""
    close = group["close"].astype(float)
    result = pd.DataFrame({"ticker": group["ticker"], "trade_date": group["trade_date"], "close": close})
    for window in SMA_WINDOWS:
        result[f"sma_{window}"] = close.rolling(window, min_periods=window).mean()
    result["rsi_14"] = compute_rsi(close)
    result["ema_12"] = compute_ema(close, EMA_FAST)
    result["ema_26"] = compute_ema(close, EMA_SLOW)
    result["macd"] = result["ema_12"] - result["ema_26"]
    result["macd_signal"] = compute_ema(result["macd"], SIGNAL_SPAN)
    result["macd_hist"] = result["macd"] - result["macd_signal"]
    return result[OUTPUT_COLUMNS]


def compute_all(frame: pd.DataFrame) -> pd.DataFrame:
    """Compute indicators for every ticker and return one combined frame."""
    parts = [indicators_for_ticker(group.sort_values("trade_date")) for _, group in frame.groupby("ticker", sort=True)]
    return pd.concat(parts, ignore_index=True)


def write_csv(frame: pd.DataFrame, path: Path) -> None:
    """Write a frame to CSV with fixed precision and ISO dates."""
    path.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(path, index=False, float_format="%.6f", date_format="%Y-%m-%d")


def plot_ticker(result: pd.DataFrame, ticker: str, path: Path) -> None:
    """Save a three-panel chart: price with SMA, RSI, and MACD."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    path.parent.mkdir(parents=True, exist_ok=True)
    figure, (ax_price, ax_rsi, ax_macd) = plt.subplots(3, 1, figsize=(10, 9), sharex=True, gridspec_kw={"height_ratios": [3, 1.5, 1.5]})
    dates = result["trade_date"]
    ax_price.plot(dates, result["close"], label="Close", color="black", linewidth=1.2)
    ax_price.plot(dates, result["sma_20"], label="SMA 20", color="tab:blue")
    ax_price.plot(dates, result["sma_50"], label="SMA 50", color="tab:orange")
    ax_price.set_title(f"{ticker} - price, SMA, RSI and MACD (local reference)")
    ax_price.legend(loc="upper left")
    ax_price.grid(alpha=0.3)
    ax_rsi.plot(dates, result["rsi_14"], color="tab:purple", label="RSI 14")
    ax_rsi.axhline(70, color="tab:red", linestyle="--", linewidth=0.8)
    ax_rsi.axhline(30, color="tab:green", linestyle="--", linewidth=0.8)
    ax_rsi.set_ylim(0, 100)
    ax_rsi.legend(loc="upper left")
    ax_rsi.grid(alpha=0.3)
    colors = np.where(result["macd_hist"] >= 0, "tab:green", "tab:red")
    ax_macd.bar(dates, result["macd_hist"], color=colors, width=0.8, label="Histogram")
    ax_macd.plot(dates, result["macd"], color="tab:blue", label="MACD")
    ax_macd.plot(dates, result["macd_signal"], color="tab:orange", label="Signal")
    ax_macd.legend(loc="upper left")
    ax_macd.grid(alpha=0.3)
    figure.autofmt_xdate()
    figure.tight_layout()
    figure.savefig(path, dpi=120)
    plt.close(figure)


def check(condition: bool, message: str) -> None:
    """Raise ValueError with a message when a self-test condition fails."""
    if not condition:
        raise ValueError(message)


def write_synthetic_partitions(raw_dir: Path) -> None:
    """Write two overlapping dt partitions for ticker TEST with one revised close."""
    rng = np.random.default_rng(7)
    closes = 100 + np.cumsum(rng.normal(0, 1, 70))
    dates = pd.bdate_range("2026-09-01", periods=70)
    for dt, start, stop in (("2026-12-09", 0, 65), ("2026-12-10", 5, 70)):
        folder = raw_dir / f"dt={dt}" / "ticker=TEST"
        folder.mkdir(parents=True)
        lines = []
        for index in range(start, stop):
            close = float(closes[index]) + (1000.0 if dt == "2026-12-09" and index == 10 else 0.0)
            row = {"trade_date": dates[index].strftime("%Y-%m-%d"), "open": close, "high": close, "low": close, "close": close, "volume": 1000}
            lines.append(json.dumps(row))
        (folder / "data.json").write_text("\n".join(lines) + "\n", encoding="utf-8")


def run_self_test() -> None:
    """Verify RSI against hand-computed Wilder values, EMA against a manual loop, and the pipeline on synthetic partitions."""
    closes = [44.34, 44.09, 44.15, 43.61, 44.33, 44.83, 45.10, 45.42, 45.84, 46.08, 45.89, 46.03, 45.61, 46.28, 46.28, 46.00, 46.03, 46.41, 46.22, 45.64, 46.21, 46.25, 45.71, 46.45, 45.78, 45.35, 44.03, 44.18, 44.22, 44.57, 43.42, 42.66, 43.13]
    rsi = compute_rsi(pd.Series(closes))
    expected = {14: 70.46, 15: 66.25, 16: 66.48, 17: 69.35, 18: 66.29, 19: 57.92}
    for position, value in expected.items():
        check(abs(rsi.iloc[position] - value) < 0.01, f"RSI at {position}: {rsi.iloc[position]:.4f} != {value}")
    check(rsi.iloc[:14].isna().all(), "RSI must be empty before position 14")

    series = pd.Series(closes)
    alpha = 2 / (EMA_FAST + 1)
    manual = series.iloc[0]
    for value in series.iloc[1:EMA_FAST]:
        manual = alpha * value + (1 - alpha) * manual
    check(abs(compute_ema(series, EMA_FAST).iloc[EMA_FAST - 1] - manual) < 1e-9, "EMA does not match the manual recursion")

    with tempfile.TemporaryDirectory() as folder:
        raw_dir = Path(folder)
        write_synthetic_partitions(raw_dir)
        frame = load_raw(raw_dir)
        unique = deduplicate(frame)
        check(len(frame) == 130 and len(unique) == 70, f"Deduplication gave {len(unique)} rows from {len(frame)}")
        check(float(unique.loc[10, "close"]) < 500, "Deduplication must keep the latest dt partition")
        result = compute_all(unique)
        check(result["sma_50"].first_valid_index() == 49, "SMA50 must start at position 49")
        check(result["rsi_14"].first_valid_index() == 14, "RSI14 must start at position 14")
        check(result["macd"].first_valid_index() == 25, "MACD must start at position 25")
        check(result["macd_signal"].first_valid_index() == 33, "Signal must start at position 33")
        check(bool(np.allclose(result["macd_hist"].dropna(), (result["macd"] - result["macd_signal"]).dropna())), "Histogram mismatch")
    sys.stdout.write("Self-test passed\n")


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    """Parse command-line options."""
    parser = argparse.ArgumentParser(description="Compute local reference indicators from raw price files.")
    parser.add_argument("--raw-dir", type=Path, default=Path("data/raw/prices"), help="Root of the dt=/ticker= partitions.")
    parser.add_argument("--out-file", type=Path, default=Path("data/curated/indicators_local.csv"), help="Full reference CSV (not committed).")
    parser.add_argument("--sample-dir", type=Path, default=Path("docs/evidence/indicators"), help="Folder for sample CSV files and charts (committed).")
    parser.add_argument("--sample-rows", type=int, default=20, help="Rows kept per ticker in the sample CSV.")
    parser.add_argument("--tickers", nargs="+", help="Limit processing to these tickers.")
    parser.add_argument("--tail", type=int, default=5, help="Rows printed per ticker for manual checking.")
    parser.add_argument("--no-charts", action="store_true", help="Skip chart generation.")
    parser.add_argument("--self-test", action="store_true", help="Run the offline self-test and exit.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Run the indicator pipeline and return a process exit code."""
    args = parse_args(argv)
    if args.self_test:
        run_self_test()
        return 0
    frame = deduplicate(load_raw(args.raw_dir, args.tickers))
    result = compute_all(frame)
    write_csv(result, args.out_file)
    sys.stdout.write(f"Wrote {len(result)} rows to {args.out_file}\n")
    for ticker, group in result.groupby("ticker", sort=True):
        sessions = len(group)
        sys.stdout.write(f"\n{ticker}: {sessions} sessions\n")
        if sessions < 50:
            sys.stdout.write(f"  warning: fewer than 50 sessions, sma_50 is empty for {ticker}\n")
        sys.stdout.write(group.tail(args.tail).to_string(index=False, float_format=lambda value: f"{value:.4f}") + "\n")
        write_csv(group.tail(args.sample_rows), args.sample_dir / f"{ticker}-sample.csv")
        if not args.no_charts:
            plot_ticker(group, str(ticker), args.sample_dir / f"{ticker}-indicators.png")
    return 0


if __name__ == "__main__":
    sys.exit(main())
