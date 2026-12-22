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
