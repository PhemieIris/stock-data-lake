"""Offline unit tests for indicator calculations, deduplication, and Glue-vs-local validation."""

from __future__ import annotations

import pandas as pd
import pytest

from local.indicators import compute_rsi, deduplicate, indicators_for_ticker
from local.validate import compare_ticker


def test_deduplicate_keeps_latest_dt():
    frame = pd.DataFrame(
        {
            "ticker": ["AAPL", "AAPL", "AAPL"],
            "trade_date": pd.to_datetime(["2026-12-16", "2026-12-16", "2026-12-17"]),
            "dt": ["2026-12-16", "2026-12-17", "2026-12-17"],
            "close": [100.0, 101.5, 102.0],
        }
    )
    result = deduplicate(frame)
    assert len(result) == 2
    row = result.loc[result["trade_date"] == pd.Timestamp("2026-12-16")].iloc[0]
    assert row["close"] == 101.5
    assert row["dt"] == "2026-12-17"


def test_compute_rsi_monotonic_up_is_100():
    close = pd.Series([float(i) for i in range(1, 25)])
    rsi = compute_rsi(close, period=14)
    assert rsi.iloc[:14].isna().all()
    assert rsi.iloc[14:].eq(100.0).all()


def test_indicators_for_ticker_shapes_and_null_windows():
    dates = pd.date_range("2026-01-01", periods=60, freq="B")
    frame = pd.DataFrame(
        {
            "ticker": ["AAPL"] * 60,
            "trade_date": dates,
            "close": [100.0 + i * 0.5 for i in range(60)],
        }
    )
    result = indicators_for_ticker(frame)
    assert len(result) == 60
    assert result["sma_20"].iloc[:19].isna().all()
    assert result["sma_20"].iloc[19:].notna().all()
    assert result["sma_50"].iloc[:49].isna().all()
    assert result["sma_50"].iloc[49:].notna().all()
    assert result["macd_hist"].iloc[-1] == pytest.approx(result["macd"].iloc[-1] - result["macd_signal"].iloc[-1])


def test_compare_ticker_passes_within_rounding_tolerance():
    dates = pd.date_range("2026-01-01", periods=60, freq="B")
    base = indicators_for_ticker(pd.DataFrame({"ticker": ["AAPL"] * 60, "trade_date": dates, "close": [150.0 + (i % 7) for i in range(60)]}))
    rounded = base.copy()
    for col in ["close", "sma_20", "sma_50", "rsi_14", "ema_12", "ema_26", "macd", "macd_signal", "macd_hist"]:
        rounded[col] = rounded[col].round(6)
    summary = compare_ticker(base, rounded, "AAPL", tolerance=1e-6)
    assert summary["passed"] is True
    assert summary["only_one_side"] == 0
    assert summary["null_mismatch"] == 0
    assert float(summary["max_diff"]) <= 1e-6
