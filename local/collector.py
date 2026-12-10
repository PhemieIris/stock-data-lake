"""
Alpha Vantage daily price collector (local).

Fetches TIME_SERIES_DAILY for each ticker and writes one JSON Lines file per ticker:
    data/raw/prices/dt=YYYY-MM-DD/ticker=XXX/data.json
Each line is one trading day with the fields trade_date, open, high, low, close, volume.
The ticker and the collection date (dt, UTC) live only in the path, as Hive partitions,
so they are not repeated inside the file.

Usage:
    uv run python local/collector.py
    uv run python local/collector.py --tickers AAPL,MSFT
    uv run python local/collector.py --outputsize full --force
    uv run python local/collector.py --date 2026-12-10 --out-dir data/raw

Configuration (environment variable or .env): ALPHAVANTAGE_API_KEY, TICKERS.
Existing files are skipped unless --force is given, which protects the free-tier quota
(about 25 requests per day). A quota response stops the run immediately.
Exit code is 0 when every ticker succeeded or was skipped, otherwise 1.
"""

import argparse
import json
import logging
import os
import re
import sys
import time
from datetime import datetime
from pathlib import Path

import requests

BASE_URL = "https://www.alphavantage.co/query"
TIMEOUT_SECONDS = 15
MAX_ATTEMPTS = 3
BACKOFF_SECONDS = 2
DEFAULT_TICKERS = "AAPL,MSFT,GOOGL,AMZN,TSLA"
TICKER_PATTERN = re.compile(r"^[A-Z][A-Z0-9.\-]{0,9}$")
PROJECT_ROOT = Path(__file__).resolve().parent.parent

log = logging.getLogger("collector")

class AlphaVantageError(Exception):
    pass

class QuotaError(AlphaVantageError):
    pass

def load_env_file(path):
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        name, value = line.split("=", 1)
        os.environ.setdefault(name.strip(), value.strip().strip('"').strip("'"))

def redact(text, secret):
    return text.replace(secret, "***") if secret else text

def parse_tickers(raw):
    tickers = []
    for item in raw.split(","):
        ticker = item.strip().upper()
        if not ticker:
            continue
        if not TICKER_PATTERN.match(ticker):
            raise ValueError(f"Invalid ticker symbol: {ticker!r}")
        if ticker not in tickers:
            tickers.append(ticker)
    if not tickers:
        raise ValueError("No tickers provided")
    return tickers

def parse_date(value):
    try:
        return datetime.strptime(value, "%Y-%m-%d").date().isoformat()
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"Expected YYYY-MM-DD, got {value!r}") from exc

def check_payload(payload):
    if "Error Message" in payload:
        raise AlphaVantageError(f"Error Message: {payload['Error Message']}")
    for field in ("Note", "Information"):
        if field in payload:
            raise QuotaError(f"{field}: {payload[field]}")
    if "Time Series (Daily)" not in payload:
        raise AlphaVantageError(f"Unexpected response, keys: {list(payload)}")

def to_rows(payload):
    check_payload(payload)
    rows = []
    for trade_date, values in payload["Time Series (Daily)"].items():
        rows.append(
            {
                "trade_date": trade_date,
                "open": float(values["1. open"]),
                "high": float(values["2. high"]),
                "low": float(values["3. low"]),
                "close": float(values["4. close"]),
                "volume": int(values["5. volume"]),
            }
        )
    if not rows:
        raise AlphaVantageError("Empty time series")
    rows.sort(key=lambda row: row["trade_date"])
    return rows

def fetch_daily(ticker, api_key, outputsize):
    params = {
        "function": "TIME_SERIES_DAILY",
        "symbol": ticker,
        "outputsize": outputsize,
        "apikey": api_key,
    }
    last_error = None
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            response = requests.get(BASE_URL, params=params, timeout=TIMEOUT_SECONDS)
            response.raise_for_status()
            return response.json()
        except (requests.exceptions.RequestException, ValueError) as exc:
            last_error = redact(str(exc), api_key)
            log.warning(
                "%s: attempt %d of %d failed: %s",
                ticker,
                attempt,
                MAX_ATTEMPTS,
                last_error,
            )
            if attempt < MAX_ATTEMPTS:
                time.sleep(BACKOFF_SECONDS * attempt)
    raise AlphaVantageError(
        f"Request failed after {MAX_ATTEMPTS} attempts: {last_error}"
    )

def output_path(out_dir, dt, ticker):
    return out_dir / "prices" / f"dt={dt}" / f"ticker={ticker}" / "data.json"

def write_rows(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = path.with_name(path.name + ".tmp")
    with temp_path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, separators=(",", ":")) + "\n")
    os.replace(temp_path, path)

def collect(tickers, api_key, dt, out_dir, outputsize, delay, force):
    results = {}
    requested = False
    for ticker in tickers:
        path = output_path(out_dir, dt, ticker)
        if path.exists() and not force:
            results[ticker] = "skipped (file exists)"
            continue
        if requested:
            time.sleep(delay)
        requested = True
        try:
            rows = to_rows(fetch_daily(ticker, api_key, outputsize))
        except QuotaError as exc:
            log.error("%s: %s", ticker, exc)
            results[ticker] = "failed (quota or key problem, run stopped)"
            break
        except AlphaVantageError as exc:
            log.error("%s: %s", ticker, exc)
            results[ticker] = f"failed: {exc}"
            continue
        write_rows(path, rows)
        results[ticker] = (
            f"ok ({len(rows)} rows, {rows[0]['trade_date']} to {rows[-1]['trade_date']})"
        )
    for ticker in tickers:
        results.setdefault(ticker, "not attempted")
    return results

def main():
    parser = argparse.ArgumentParser(
        description="Collect Alpha Vantage daily prices into partitioned JSON Lines files"
    )
    parser.add_argument(
        "--tickers",
        help="comma-separated symbols; defaults to TICKERS or the five project tickers",
    )
    parser.add_argument(
        "--date",
        type=parse_date,
        default=time.strftime("%Y-%m-%d", time.gmtime()),
        help="dt partition, YYYY-MM-DD (default: today UTC)",
    )
    parser.add_argument("--out-dir", type=Path, default=PROJECT_ROOT / "data" / "raw")
    parser.add_argument("--outputsize", choices=("compact", "full"), default="compact")
    parser.add_argument(
        "--delay", type=float, default=1.5, help="seconds between requests"
    )
    parser.add_argument(
        "--force", action="store_true", help="overwrite existing files (uses quota)"
    )
    args = parser.parse_args()

    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s"
    )
    load_env_file(PROJECT_ROOT / ".env")

    api_key = os.environ.get("ALPHAVANTAGE_API_KEY", "")
    if not api_key:
        log.error("ALPHAVANTAGE_API_KEY is not set (environment variable or .env)")
        return 1
    try:
        tickers = parse_tickers(
            args.tickers or os.environ.get("TICKERS", DEFAULT_TICKERS)
        )
    except ValueError as exc:
        log.error("%s", exc)
        return 1

    log.info(
        "Collecting %d ticker(s) into %s for dt=%s",
        len(tickers),
        args.out_dir,
        args.date,
    )
    results = collect(
        tickers,
        api_key,
        args.date,
        args.out_dir,
        args.outputsize,
        args.delay,
        args.force,
    )

    for ticker, status in results.items():
        print(f"{ticker:<8} {status}")
    failed = [
        t for t, s in results.items() if s.startswith(("failed", "not attempted"))
    ]
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())