"""AWS Glue Python shell job: read raw price files from S3, deduplicate, compute SMA, RSI and MACD, and write one Parquet file per ticker to the curated zone. Calculation functions mirror local/indicators.py."""

from __future__ import annotations

import argparse
import io
import json
import re
import sys

import boto3
import numpy as np
import pandas as pd

SMA_WINDOWS = (20, 50)
RSI_PERIOD = 14
EMA_FAST = 12
EMA_SLOW = 26
SIGNAL_SPAN = 9
MIN_SESSIONS = 50
NUMERIC_COLUMNS = ["open", "high", "low", "close", "volume"]
OUTPUT_COLUMNS = ["ticker", "trade_date", "close", "sma_20", "sma_50", "rsi_14", "ema_12", "ema_26", "macd", "macd_signal", "macd_hist"]
KEY_PATTERN = re.compile(r"dt=([^/]+)/ticker=([^/]+)/data\.json$")
CHART_PREFIX = "curated/charts"


def render_chart_png(group: pd.DataFrame, ticker: str) -> bytes:
    """Render the three-panel chart (price with SMA, RSI, MACD) for one ticker as PNG bytes."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    figure, (ax_price, ax_rsi, ax_macd) = plt.subplots(3, 1, figsize=(10, 9), sharex=True, gridspec_kw={"height_ratios": [3, 1.5, 1.5]})
    dates = pd.to_datetime(group["trade_date"])
    ax_price.plot(dates, group["close"], label="Close", color="black", linewidth=1.2)
    ax_price.plot(dates, group["sma_20"], label="SMA 20", color="tab:blue")
    ax_price.plot(dates, group["sma_50"], label="SMA 50", color="tab:orange")
    ax_price.set_title(f"{ticker} - price, SMA, RSI and MACD (AWS Glue output)")
    ax_price.legend(loc="upper left")
    ax_price.grid(alpha=0.3)
    ax_rsi.plot(dates, group["rsi_14"], color="tab:purple", label="RSI 14")
    ax_rsi.axhline(70, color="tab:red", linestyle="--", linewidth=0.8)
    ax_rsi.axhline(30, color="tab:green", linestyle="--", linewidth=0.8)
    ax_rsi.set_ylim(0, 100)
    ax_rsi.legend(loc="upper left")
    ax_rsi.grid(alpha=0.3)
    colors = np.where(group["macd_hist"] >= 0, "tab:green", "tab:red")
    ax_macd.bar(dates, group["macd_hist"], color=colors, width=0.8, label="Histogram")
    ax_macd.plot(dates, group["macd"], color="tab:blue", label="MACD")
    ax_macd.plot(dates, group["macd_signal"], color="tab:orange", label="Signal")
    ax_macd.legend(loc="upper left")
    ax_macd.grid(alpha=0.3)
    figure.autofmt_xdate()
    figure.tight_layout()
    buffer = io.BytesIO()
    figure.savefig(buffer, format="png", dpi=120)
    plt.close(figure)
    return buffer.getvalue()


def upload_charts(result: pd.DataFrame, bucket: str) -> int:
    """Upload one latest.png per ticker to S3 and return how many charts were written."""
    client = boto3.client("s3")
    count = 0
    for ticker, group in result.groupby("ticker", sort=True):
        body = render_chart_png(group.sort_values("trade_date"), str(ticker))
        client.put_object(Bucket=bucket, Key=f"{CHART_PREFIX}/ticker={ticker}/latest.png", Body=body, ContentType="image/png")
        count += 1
    return count


def list_raw_keys(client: object, bucket: str, prefix: str) -> list[str]:
    """List every raw data.json key under the prefix."""
    keys: list[str] = []
    paginator = client.get_paginator("list_objects_v2")
    for page in paginator.paginate(Bucket=bucket, Prefix=prefix):
        keys.extend(item["Key"] for item in page.get("Contents", []) if KEY_PATTERN.search(item["Key"]))
    return sorted(keys)


def load_raw(client: object, bucket: str, prefix: str, tickers: list[str] | None = None) -> pd.DataFrame:
    """Read every raw data.json into one frame with dt and ticker columns taken from the key."""
    records: list[dict[str, object]] = []
    for key in list_raw_keys(client, bucket, prefix):
        match = KEY_PATTERN.search(key)
        dt, ticker = match.group(1), match.group(2)
        if tickers and ticker not in tickers:
            continue
        body = client.get_object(Bucket=bucket, Key=key)["Body"].read().decode("utf-8")
        for line in body.splitlines():
            text = line.strip()
            if not text:
                continue
            row = json.loads(text)
            row["dt"] = dt
            row["ticker"] = ticker
            records.append(row)
    if not records:
        message = f"No raw files found under s3://{bucket}/{prefix}"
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


def to_parquet_bytes(frame: pd.DataFrame) -> bytes:
    """Serialise one ticker's rows to Parquet; ticker stays in the S3 path only and trade_date is a DATE."""
    output = frame.drop(columns=["ticker"]).copy()
    output["trade_date"] = output["trade_date"].dt.date
    buffer = io.BytesIO()
    output.to_parquet(buffer, index=False, engine="pyarrow", compression="snappy")
    return buffer.getvalue()


def write_curated(client: object, bucket: str, prefix: str, result: pd.DataFrame) -> dict[str, int]:
    """Write one part-0000.parquet per ticker, overwriting the previous run, and return row counts."""
    counts: dict[str, int] = {}
    for ticker, group in result.groupby("ticker", sort=True):
        key = f"{prefix}ticker={ticker}/part-0000.parquet"
        client.put_object(Bucket=bucket, Key=key, Body=to_parquet_bytes(group))
        counts[str(ticker)] = len(group)
        sys.stdout.write(f"Wrote {len(group)} rows to s3://{bucket}/{key}\n")
        if len(group) < MIN_SESSIONS:
            sys.stdout.write(f"WARNING: {ticker} has fewer than {MIN_SESSIONS} sessions, sma_50 is empty\n")
    return counts


def run(client: object, bucket: str, raw_prefix: str, curated_prefix: str, tickers: list[str] | None) -> dict[str, int]:
    """Run the full pipeline: load raw, deduplicate, compute indicators, write Parquet, and upload charts."""
    raw = load_raw(client, bucket, raw_prefix, tickers)
    unique = deduplicate(raw)
    sys.stdout.write(f"Raw rows: {len(raw)}, unique (ticker, trade_date) rows: {len(unique)}\n")
    result = compute_all(unique)
    counts = write_curated(client, bucket, curated_prefix, result)
    try:
        uploaded = upload_charts(result, bucket)
        print(f"charts uploaded: {uploaded}")
    except Exception as error:
        print(f"charts failed: {error!r}")
    return counts


def main(argv: list[str] | None = None) -> int:
    """Parse job arguments and run the pipeline against S3."""
    parser = argparse.ArgumentParser(description="Compute SMA, RSI and MACD from raw prices and write curated Parquet.")
    parser.add_argument("--bucket", required=True)
    parser.add_argument("--raw-prefix", default="raw/prices/")
    parser.add_argument("--curated-prefix", default="curated/indicators/")
    parser.add_argument("--tickers", help="Comma-separated tickers; default is all found in raw.")
    args, _ = parser.parse_known_args(argv)
    tickers = [item.strip().upper() for item in args.tickers.split(",")] if args.tickers else None
    run(boto3.client("s3"), args.bucket, args.raw_prefix, args.curated_prefix, tickers)
    return 0


if __name__ == "__main__":
    sys.exit(main())
