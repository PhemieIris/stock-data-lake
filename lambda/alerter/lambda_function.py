"""Publish an SNS digest when the latest Athena indicator rows trigger an RSI or MACD rule."""

from __future__ import annotations

import json
import logging
import math
import os
import time
from datetime import date, datetime, timezone
from typing import Any

import boto3
from botocore.client import BaseClient
from botocore.exceptions import ClientError

RSI_OVERBOUGHT = 70.0
RSI_OVERSOLD = 30.0
POLL_SECONDS = 1.0
POLL_DEADLINE_SECONDS = 35.0
SUBJECT_PREFIX = "[StockDataLake]"
LOGGER = logging.getLogger()
LOGGER.setLevel(logging.INFO)

LATEST_SIGNALS_SQL = """
WITH ranked AS (
    SELECT
        ticker,
        CAST(trade_date AS DATE) AS trade_date,
        close,
        rsi_14,
        macd,
        macd_signal,
        macd_hist,
        LAG(macd_hist) OVER (PARTITION BY ticker ORDER BY CAST(trade_date AS DATE)) AS prev_macd_hist,
        ROW_NUMBER() OVER (PARTITION BY ticker ORDER BY CAST(trade_date AS DATE) DESC) AS rn
    FROM indicators
    WHERE CAST(trade_date AS DATE) <= DATE '__AS_OF__'
)
SELECT ticker, CAST(trade_date AS VARCHAR) AS trade_date, close, rsi_14, macd, macd_signal, macd_hist, prev_macd_hist
FROM ranked
WHERE rn = 1
ORDER BY ticker
"""


def resolve_as_of(event: dict[str, Any]) -> str:
    """Return the evaluation date from the event, defaulting to today in UTC, and reject invalid dates."""
    raw = event.get("as_of") or datetime.now(tz=timezone.utc).date().isoformat()
    return date.fromisoformat(str(raw)).isoformat()


def athena_client() -> BaseClient:
    """Create an Athena client in the Lambda Region."""
    return boto3.client("athena")


def wait_for_query(client: BaseClient, query_id: str) -> None:
    """Poll Athena until the query succeeds, or raise on failure or timeout."""
    deadline = time.monotonic() + POLL_DEADLINE_SECONDS
    while time.monotonic() < deadline:
        status = client.get_query_execution(QueryExecutionId=query_id)["QueryExecution"]["Status"]
        state = status["State"]
        if state == "SUCCEEDED":
            return
        if state in {"FAILED", "CANCELLED"}:
            message = f"Athena query {state}: {status.get('StateChangeReason', 'no reason given')}"
            raise RuntimeError(message)
        time.sleep(POLL_SECONDS)
    message = f"Athena query {query_id} did not finish in time"
    raise TimeoutError(message)


def read_rows(client: BaseClient, query_id: str) -> list[dict[str, str | None]]:
    """Read every result row as a dict keyed by the header row."""
    rows: list[dict[str, str | None]] = []
    header: list[str | None] | None = None
    for page in client.get_paginator("get_query_results").paginate(QueryExecutionId=query_id):
        for raw in page["ResultSet"]["Rows"]:
            values = [cell.get("VarCharValue") for cell in raw["Data"]]
            if header is None:
                header = values
                continue
            rows.append(dict(zip(header, values, strict=True)))
    return rows


def run_query(as_of: str) -> list[dict[str, str | None]]:
    """Run the latest-signals query in the configured workgroup and return its rows."""
    client = athena_client()
    started = client.start_query_execution(
        QueryString=LATEST_SIGNALS_SQL.replace("__AS_OF__", as_of),
        QueryExecutionContext={"Database": os.environ["DATABASE"]},
        WorkGroup=os.environ["WORKGROUP"],
        ResultConfiguration={"OutputLocation": f"s3://{os.environ['BUCKET']}/athena-results/"},
    )
    query_id = started["QueryExecutionId"]
    wait_for_query(client, query_id)
    return read_rows(client, query_id)


def to_float(value: str | None) -> float | None:
    """Convert an Athena string to a float, mapping blanks and NaN to None."""
    if value is None or value == "":
        return None
    number = float(value)
    return None if math.isnan(number) else number


def normalize(row: dict[str, str | None]) -> dict[str, Any]:
    """Convert one Athena row to typed values."""
    return {
        "ticker": row["ticker"],
        "trade_date": row["trade_date"],
        "close": to_float(row["close"]),
        "rsi_14": to_float(row["rsi_14"]),
        "macd": to_float(row["macd"]),
        "macd_signal": to_float(row["macd_signal"]),
        "macd_hist": to_float(row["macd_hist"]),
        "prev_macd_hist": to_float(row["prev_macd_hist"]),
    }


def detect_signals(row: dict[str, Any]) -> list[str]:
    """Return the signal labels triggered by one ticker row."""
    signals: list[str] = []
    rsi = row.get("rsi_14")
    if rsi is not None:
        if rsi > RSI_OVERBOUGHT:
            signals.append("RSI overbought (> 70)")
        elif rsi < RSI_OVERSOLD:
            signals.append("RSI oversold (< 30)")
    hist = row.get("macd_hist")
    previous = row.get("prev_macd_hist")
    if hist is not None and previous is not None:
        if previous < 0 <= hist:
            signals.append("MACD bullish crossover")
        elif previous > 0 >= hist:
            signals.append("MACD bearish crossover")
    return signals


def collect_alerts(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Keep only the rows that triggered at least one signal."""
    return [{**row, "signals": detect_signals(row)} for row in rows if detect_signals(row)]


def fmt(value: float | None, digits: int) -> str:
    """Format a number with fixed decimals, or n/a when missing."""
    return "n/a" if value is None else f"{value:.{digits}f}"


def build_message(alerts: list[dict[str, Any]], signal_date: str) -> str:
    """Build the plain-text digest body."""
    lines = [f"StockDataLake signals for {signal_date}", ""]
    for alert in alerts:
        lines.append(f"{alert['ticker']} ({alert['trade_date']}): close {fmt(alert['close'], 2)}, RSI {fmt(alert['rsi_14'], 2)}, MACD {fmt(alert['macd'], 3)}, signal {fmt(alert['macd_signal'], 3)}")
        lines.extend(f"  - {signal}" for signal in alert["signals"])
    lines.extend(["", "Source: Alpha Vantage daily prices. Personal coursework project, not financial advice."])
    return "\n".join(lines)


def marker_key(alert: dict[str, Any]) -> str:
    """Return the idempotency marker key for one ticker and trade date."""
    return f"alerts/dt={alert['trade_date']}/ticker={alert['ticker']}.json"


def marker_exists(bucket: str, key: str) -> bool:
    """Return True when the idempotency marker object already exists."""
    try:
        boto3.client("s3").head_object(Bucket=bucket, Key=key)
    except ClientError as error:
        if error.response["Error"]["Code"] in {"404", "NoSuchKey", "NotFound"}:
            return False
        raise
    return True


def lambda_handler(event: dict[str, Any], context: object) -> dict[str, Any]:
    """Evaluate the latest signals and publish one digest email when any rule fires."""
    as_of = resolve_as_of(event)
    rows = [normalize(row) for row in run_query(as_of)]
    alerts = collect_alerts(rows)
    LOGGER.info("as_of=%s tickers_checked=%d tickers_with_signals=%d", as_of, len(rows), len(alerts))
    if not alerts:
        return {"status": "no_signals", "as_of": as_of, "checked": len(rows)}
    if event.get("dry_run"):
        return {"status": "dry_run", "as_of": as_of, "alerts": alerts}
    bucket = os.environ["BUCKET"]
    pending = [alert for alert in alerts if event.get("force") or not marker_exists(bucket, marker_key(alert))]
    if not pending:
        LOGGER.info("skipped: all signals already sent")
        return {"status": "skipped", "as_of": as_of}
    signal_date = max(alert["trade_date"] for alert in pending)
    subject = f"{SUBJECT_PREFIX} {len(pending)} ticker(s) with signals on {signal_date}"
    boto3.client("sns").publish(TopicArn=os.environ["TOPIC_ARN"], Subject=subject, Message=build_message(pending, signal_date))
    s3 = boto3.client("s3")
    for alert in pending:
        s3.put_object(Bucket=bucket, Key=marker_key(alert), Body=json.dumps({"as_of": as_of, "alerts": [alert]}).encode("utf-8"), ContentType="application/json")
    LOGGER.info("sent: %s, %d marker(s) written", subject, len(pending))
    return {"status": "sent", "as_of": as_of, "alerts": pending}
