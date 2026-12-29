"""Offline tests for the alerter signal rules, date handling and message formatting."""

from __future__ import annotations

import importlib.util
import math
import sys
import types
from pathlib import Path

import pytest


def _ensure_boto_stubs() -> None:
    """Install minimal boto3/botocore stubs when running offline without AWS SDK installed."""
    if importlib.util.find_spec("boto3") is not None:
        return
    boto3_mod = types.ModuleType("boto3")
    botocore_mod = types.ModuleType("botocore")
    client_mod = types.ModuleType("botocore.client")
    exc_mod = types.ModuleType("botocore.exceptions")
    client_mod.BaseClient = object
    exc_mod.ClientError = type("ClientError", (Exception,), {})
    sys.modules.setdefault("boto3", boto3_mod)
    sys.modules.setdefault("botocore", botocore_mod)
    sys.modules.setdefault("botocore.client", client_mod)
    sys.modules.setdefault("botocore.exceptions", exc_mod)


_ensure_boto_stubs()
MODULE_PATH = Path(__file__).resolve().parents[1] / "lambda" / "alerter" / "lambda_function.py"
SPEC = importlib.util.spec_from_file_location("alerter_function", MODULE_PATH)
alerter = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(alerter)


def make_row(**overrides: float | None) -> dict[str, object]:
    """Build a neutral ticker row that triggers no signal unless overridden."""
    row: dict[str, object] = {"ticker": "AAPL", "trade_date": "2026-12-18", "close": 100.0, "rsi_14": 50.0, "macd": 0.5, "macd_signal": 0.4, "macd_hist": 0.1, "prev_macd_hist": 0.2}
    row.update(overrides)
    return row


def test_rsi_overbought_and_oversold() -> None:
    """RSI above 70 and below 30 each give one signal."""
    high = alerter.detect_signals(make_row(rsi_14=71.0))
    low = alerter.detect_signals(make_row(rsi_14=29.0))
    assert len(high) == 1
    assert "overbought" in high[0]
    assert len(low) == 1
    assert "oversold" in low[0]


def test_rsi_thresholds_are_exclusive() -> None:
    """RSI exactly 70 or 30 gives no signal."""
    assert alerter.detect_signals(make_row(rsi_14=70.0)) == []
    assert alerter.detect_signals(make_row(rsi_14=30.0)) == []


def test_macd_crossovers() -> None:
    """A histogram sign change gives a bullish or bearish crossover."""
    bullish = alerter.detect_signals(make_row(prev_macd_hist=-0.5, macd_hist=0.2))
    bearish = alerter.detect_signals(make_row(prev_macd_hist=0.5, macd_hist=-0.2))
    assert len(bullish) == 1
    assert "bullish" in bullish[0]
    assert len(bearish) == 1
    assert "bearish" in bearish[0]


def test_macd_crossover_zero_boundaries_match_q4() -> None:
    """Zero boundaries follow sql/signals.sql Q4: prev < 0 <= hist (bullish), prev > 0 >= hist (bearish)."""
    bullish_to_zero = alerter.detect_signals(make_row(prev_macd_hist=-0.5, macd_hist=0.0))
    bearish_to_zero = alerter.detect_signals(make_row(prev_macd_hist=0.5, macd_hist=0.0))
    assert len(bullish_to_zero) == 1
    assert "bullish" in bullish_to_zero[0]
    assert len(bearish_to_zero) == 1
    assert "bearish" in bearish_to_zero[0]
    assert alerter.detect_signals(make_row(prev_macd_hist=0.0, macd_hist=0.2)) == []
    assert alerter.detect_signals(make_row(prev_macd_hist=0.0, macd_hist=-0.2)) == []
    assert alerter.detect_signals(make_row(prev_macd_hist=0.0, macd_hist=0.0)) == []


def test_missing_values_give_no_signal() -> None:
    """None values from a short history never trigger a rule."""
    assert alerter.detect_signals(make_row(rsi_14=None, macd_hist=None, prev_macd_hist=None)) == []


def test_collect_alerts_and_message() -> None:
    """Only triggered rows are kept and the message names the ticker and the signal."""
    assert alerter.collect_alerts([make_row()]) == []
    alerts = alerter.collect_alerts([make_row(), make_row(ticker="MSFT", rsi_14=75.0)])
    assert [alert["ticker"] for alert in alerts] == ["MSFT"]
    message = alerter.build_message(alerts, "2026-12-18")
    assert "MSFT" in message
    assert "overbought" in message
    assert "AAPL" not in message


def test_to_float_handles_blank_and_nan() -> None:
    """Blank, missing and NaN strings become None."""
    assert alerter.to_float(None) is None
    assert alerter.to_float("") is None
    assert alerter.to_float("NaN") is None
    assert math.isclose(alerter.to_float("12.5"), 12.5)


def test_resolve_as_of_validates_dates() -> None:
    """A valid date passes through and an invalid one is rejected."""
    assert alerter.resolve_as_of({"as_of": "2026-12-18"}) == "2026-12-18"
    with pytest.raises(ValueError):
        alerter.resolve_as_of({"as_of": "2026-13-45"})


def test_marker_key_format() -> None:
    """Marker key is scoped to both trade_date and ticker."""
    assert alerter.marker_key({"ticker": "TSLA", "trade_date": "2026-12-18"}) == "alerts/dt=2026-12-18/ticker=TSLA.json"


def _make_athena_row(**overrides: str) -> dict[str, str | None]:
    """Build a raw string Athena row for lambda_handler tests."""
    row: dict[str, str | None] = {
        "ticker": "AAPL",
        "trade_date": "2026-12-18",
        "close": "100.0",
        "rsi_14": "50.0",
        "macd": "0.5",
        "macd_signal": "0.4",
        "macd_hist": "0.1",
        "prev_macd_hist": "0.2",
    }
    row.update(overrides)
    return row


def _not_found_error() -> Exception:
    """Build a 404 ClientError compatible with both botocore and the offline stub."""
    err = alerter.ClientError({"Error": {"Code": "404"}}, "HeadObject")
    if not hasattr(err, "response"):
        err.response = {"Error": {"Code": "404"}}
    return err


def _setup_handler_fakes(monkeypatch: pytest.MonkeyPatch, initial_markers: dict[str, bytes] | None = None):
    """Patch env vars and boto3 S3/SNS clients for offline lambda_handler tests."""
    s3_store: dict[str, bytes] = dict(initial_markers or {})
    published: list[dict[str, str]] = []

    class FakeS3:
        def head_object(self, Bucket: str, Key: str) -> dict[str, str]:
            if Key not in s3_store:
                raise _not_found_error()
            return {"Key": Key}

        def put_object(self, Bucket: str, Key: str, Body: bytes, ContentType: str) -> dict[str, str]:
            s3_store[Key] = Body
            return {"Key": Key}

    class FakeSNS:
        def publish(self, TopicArn: str, Subject: str, Message: str) -> dict[str, str]:
            published.append({"TopicArn": TopicArn, "Subject": Subject, "Message": Message})
            return {"MessageId": "msg-1"}

    def fake_client(service: str):
        if service == "s3":
            return FakeS3()
        if service == "sns":
            return FakeSNS()
        raise AssertionError(f"Unexpected boto3 service: {service}")

    monkeypatch.setenv("BUCKET", "test-bucket")
    monkeypatch.setenv("TOPIC_ARN", "arn:aws:sns:us-east-1:123456789012:stock-signals")
    monkeypatch.setattr(alerter.boto3, "client", fake_client, raising=False)
    return s3_store, published


def test_delayed_ticker_still_alerts_same_day(monkeypatch: pytest.MonkeyPatch) -> None:
    """Run 1 alerts AAPL on day D; Run 2 when TSLA arrives on day D alerts only TSLA."""
    s3_store, published = _setup_handler_fakes(monkeypatch)

    aapl_row = _make_athena_row(ticker="AAPL", trade_date="2026-12-18", rsi_14="75.0")
    tsla_row = _make_athena_row(ticker="TSLA", trade_date="2026-12-18", rsi_14="25.0")

    monkeypatch.setattr(alerter, "run_query", lambda as_of: [aapl_row])
    res1 = alerter.lambda_handler({"as_of": "2026-12-18"}, None)
    assert res1["status"] == "sent"
    assert [a["ticker"] for a in res1["alerts"]] == ["AAPL"]
    assert "alerts/dt=2026-12-18/ticker=AAPL.json" in s3_store
    assert len(published) == 1
    assert "AAPL" in published[0]["Message"]

    monkeypatch.setattr(alerter, "run_query", lambda as_of: [aapl_row, tsla_row])
    res2 = alerter.lambda_handler({"as_of": "2026-12-18"}, None)
    assert res2["status"] == "sent"
    assert [a["ticker"] for a in res2["alerts"]] == ["TSLA"]
    assert "alerts/dt=2026-12-18/ticker=TSLA.json" in s3_store
    assert len(published) == 2
    assert "TSLA" in published[1]["Message"]
    assert "AAPL" not in published[1]["Message"]


def test_stale_ticker_not_resent_when_new_day_ticker_alerts(monkeypatch: pytest.MonkeyPatch) -> None:
    """AAPL stuck at D-1 (already alerted) is not resent when MSFT triggers on day D."""
    s3_store, published = _setup_handler_fakes(
        monkeypatch,
        initial_markers={"alerts/dt=2026-12-17/ticker=AAPL.json": b"{}"},
    )

    aapl_stale = _make_athena_row(ticker="AAPL", trade_date="2026-12-17", rsi_14="75.0")
    msft_new = _make_athena_row(ticker="MSFT", trade_date="2026-12-18", rsi_14="25.0")

    monkeypatch.setattr(alerter, "run_query", lambda as_of: [aapl_stale, msft_new])
    res = alerter.lambda_handler({"as_of": "2026-12-18"}, None)
    assert res["status"] == "sent"
    assert [a["ticker"] for a in res["alerts"]] == ["MSFT"]
    assert "alerts/dt=2026-12-18/ticker=MSFT.json" in s3_store
    assert len(published) == 1
    assert "2026-12-18" in published[0]["Subject"]
    assert "MSFT" in published[0]["Message"]
    assert "AAPL" not in published[0]["Message"]


def test_all_markers_exist_skips_and_force_resends(monkeypatch: pytest.MonkeyPatch) -> None:
    """When all ticker markers exist, skip unless force=True."""
    _, published = _setup_handler_fakes(
        monkeypatch,
        initial_markers={"alerts/dt=2026-12-18/ticker=AAPL.json": b"{}"},
    )
    aapl_row = _make_athena_row(ticker="AAPL", trade_date="2026-12-18", rsi_14="75.0")
    monkeypatch.setattr(alerter, "run_query", lambda as_of: [aapl_row])

    skipped = alerter.lambda_handler({"as_of": "2026-12-18"}, None)
    assert skipped == {"status": "skipped", "as_of": "2026-12-18"}
    assert len(published) == 0

    forced = alerter.lambda_handler({"as_of": "2026-12-18", "force": True}, None)
    assert forced["status"] == "sent"
    assert [a["ticker"] for a in forced["alerts"]] == ["AAPL"]
    assert len(published) == 1


def test_dry_run_skips_sns_and_s3(monkeypatch: pytest.MonkeyPatch) -> None:
    """Dry run returns alerts without publishing to SNS or writing markers."""
    s3_store, published = _setup_handler_fakes(monkeypatch)
    aapl_row = _make_athena_row(ticker="AAPL", trade_date="2026-12-18", rsi_14="75.0")
    monkeypatch.setattr(alerter, "run_query", lambda as_of: [aapl_row])

    res = alerter.lambda_handler({"as_of": "2026-12-18", "dry_run": True}, None)
    assert res["status"] == "dry_run"
    assert [a["ticker"] for a in res["alerts"]] == ["AAPL"]
    assert s3_store == {}
    assert published == []
