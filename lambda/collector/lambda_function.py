"""AWS Lambda collector: fetch Alpha Vantage daily prices and write JSON Lines files to S3 raw partitions, mirroring local/collector.py."""

from __future__ import annotations

import json
import logging
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

import boto3
from botocore.exceptions import ClientError

BASE_URL = "https://www.alphavantage.co/query"
TIMEOUT_SECONDS = 10
MAX_ATTEMPTS = 2
BACKOFF_SECONDS = 2
DELAY_SECONDS = 1.5
DEFAULT_TICKERS = "AAPL,MSFT,GOOGL,AMZN,TSLA"
OUTPUT_SIZES = ("compact", "full")
TICKER_PATTERN = re.compile(r"^[A-Z][A-Z0-9.\-]{0,9}$")
MISSING_CODES = ("404", "NoSuchKey", "NotFound")
PriceRow = dict[str, str | float | int]

log = logging.getLogger("collector")
log.setLevel(logging.INFO)
S3 = boto3.client("s3")


class AlphaVantageError(Exception):
    """Raised when Alpha Vantage returns an error or invalid response."""


class QuotaError(AlphaVantageError):
    """Raised when Alpha Vantage indicates a rate limit or quota issue."""


def redact(text: str, secret: str) -> str:
    """Mask occurrences of a secret string within text."""
    return text.replace(secret, "***") if secret else text


def parse_tickers(raw: str) -> list[str]:
    """Parse and validate a comma-separated list of ticker symbols."""
    tickers: list[str] = []
    for item in raw.split(","):
        ticker = item.strip().upper()
        if not ticker:
            continue
        if not TICKER_PATTERN.match(ticker):
            message = f"Invalid ticker symbol: {ticker!r}"
            raise ValueError(message)
        if ticker not in tickers:
            tickers.append(ticker)
    if not tickers:
        message = "No tickers provided"
        raise ValueError(message)
    return tickers


def check_payload(payload: dict[str, object]) -> None:
    """Raise AlphaVantageError or QuotaError when the payload is an error, a quota notice or malformed."""
    if "Error Message" in payload:
        message = f"Error Message: {payload['Error Message']}"
        raise AlphaVantageError(message)
    for field in ("Note", "Information"):
        if field in payload:
            message = f"{field}: {payload[field]}"
            raise QuotaError(message)
    if "Time Series (Daily)" not in payload:
        message = f"Unexpected response, keys: {list(payload)}"
        raise AlphaVantageError(message)


def to_rows(payload: dict[str, object]) -> list[PriceRow]:
    """Convert the daily time series into row dicts sorted ascending by trade_date."""
    check_payload(payload)
    series = payload["Time Series (Daily)"]
    if not isinstance(series, dict):
        message = "Time Series (Daily) is not a JSON object"
        raise AlphaVantageError(message)
    rows: list[PriceRow] = []
    for trade_date, values in series.items():
        rows.append(
            {
                "trade_date": str(trade_date),
                "open": float(values["1. open"]),
                "high": float(values["2. high"]),
                "low": float(values["3. low"]),
                "close": float(values["4. close"]),
                "volume": int(values["5. volume"]),
            }
        )
    if not rows:
        message = "Empty time series"
        raise AlphaVantageError(message)
    rows.sort(key=lambda row: str(row["trade_date"]))
    return rows


def fetch_daily(ticker: str, api_key: str, outputsize: str) -> dict[str, object]:
    """Fetch the daily time-series JSON for one ticker with retry and backoff."""
    query = urllib.parse.urlencode({"function": "TIME_SERIES_DAILY", "symbol": ticker, "outputsize": outputsize, "apikey": api_key})
    last_error: str | None = None
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            with urllib.request.urlopen(f"{BASE_URL}?{query}", timeout=TIMEOUT_SECONDS) as response:
                return json.loads(response.read().decode("utf-8"))
        except (urllib.error.URLError, TimeoutError, ValueError) as exc:
            last_error = redact(str(exc), api_key)
            log.warning("%s: attempt %d of %d failed: %s", ticker, attempt, MAX_ATTEMPTS, last_error)
            if attempt < MAX_ATTEMPTS:
                time.sleep(BACKOFF_SECONDS * attempt)
    message = f"Request failed after {MAX_ATTEMPTS} attempts: {last_error}"
    raise AlphaVantageError(message)


def object_key(dt: str, ticker: str) -> str:
    """Build the Hive-partitioned S3 key for a ticker's JSON Lines file."""
    return f"raw/prices/dt={dt}/ticker={ticker}/data.json"


def object_exists(bucket: str, key: str) -> bool:
    """Return True when the S3 object already exists."""
    try:
        S3.head_object(Bucket=bucket, Key=key)
    except ClientError as exc:
        if exc.response["Error"]["Code"] in MISSING_CODES:
            return False
        raise
    return True


def write_rows(bucket: str, key: str, rows: list[PriceRow]) -> None:
    """Write price rows to S3 in JSON Lines format."""
    body = "".join(json.dumps(row, separators=(",", ":")) + "\n" for row in rows)
    S3.put_object(Bucket=bucket, Key=key, Body=body.encode("utf-8"), ContentType="application/x-ndjson")


def collect(tickers: list[str], api_key: str, bucket: str, dt: str, outputsize: str, delay: float, force: bool) -> dict[str, str]:
    """Collect daily prices for all tickers and return a status message per ticker."""
    results: dict[str, str] = {}
    requested = False
    for ticker in tickers:
        key = object_key(dt, ticker)
        if not force and object_exists(bucket, key):
            results[ticker] = "skipped (file exists)"
            continue
        if requested:
            time.sleep(delay)
        requested = True
        try:
            rows = to_rows(fetch_daily(ticker, api_key, outputsize))
        except QuotaError as exc:
            log.error("%s: %s", ticker, redact(str(exc), api_key))
            results[ticker] = "failed (quota or key problem, run stopped)"
            break
        except AlphaVantageError as exc:
            message = redact(str(exc), api_key)
            log.error("%s: %s", ticker, message)
            results[ticker] = f"failed: {message}"
            continue
        write_rows(bucket, key, rows)
        results[ticker] = f"ok ({len(rows)} rows, {rows[0]['trade_date']} to {rows[-1]['trade_date']})"
    for ticker in tickers:
        results.setdefault(ticker, "not attempted")
    return results


def start_indicators_job(files_written: int) -> str:
    """Start the Glue indicators job when new raw files were written and return a status label."""
    if files_written == 0:
        return "skipped_no_new_data"
    try:
        run = boto3.client("glue").start_job_run(JobName=os.environ["GLUE_JOB_NAME"])
    except ClientError as error:
        if error.response["Error"]["Code"] == "ConcurrentRunsExceededException":
            return "skipped_already_running"
        raise
    return f"started:{run['JobRunId']}"


def lambda_handler(event: dict[str, object], context: object) -> dict[str, object]:
    """Run the collector for today's UTC dt partition and raise when any ticker failed."""
    api_key = os.environ["ALPHAVANTAGE_API_KEY"]
    bucket = os.environ["BUCKET"]
    raw_tickers = event.get("tickers") or os.environ.get("TICKERS", DEFAULT_TICKERS)
    if isinstance(raw_tickers, list):
        raw_tickers = ",".join(str(item) for item in raw_tickers)
    tickers = parse_tickers(str(raw_tickers))
    outputsize = str(event.get("outputsize") or os.environ.get("OUTPUTSIZE", "compact"))
    if outputsize not in OUTPUT_SIZES:
        message = f"outputsize must be one of {OUTPUT_SIZES}"
        raise ValueError(message)
    force = bool(event.get("force", False))
    dt = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    log.info("Collecting %d ticker(s) into s3://%s for dt=%s", len(tickers), bucket, dt)
    results = collect(tickers, api_key, bucket, dt, outputsize, DELAY_SECONDS, force)
    for ticker, status in results.items():
        log.info("%-8s %s", ticker, status)
    failed = [ticker for ticker, status in results.items() if status.startswith(("failed", "not attempted"))]
    if failed:
        message = f"Collector failed for: {', '.join(failed)}"
        raise RuntimeError(message)
    files_written = sum(1 for status in results.values() if status.startswith("ok ("))
    glue_status = start_indicators_job(files_written)
    log.info("glue: %s", glue_status)
    return {"dt": dt, "results": results, "glue": glue_status}
