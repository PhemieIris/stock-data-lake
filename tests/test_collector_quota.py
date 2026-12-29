"""Offline tests for the collector's handling of Alpha Vantage quota responses."""

from __future__ import annotations

import importlib.util
import sys
import types
from pathlib import Path

import pytest

SOURCE = Path(__file__).resolve().parents[1] / "lambda" / "collector" / "lambda_function.py"
KEY = "SECRETKEY123"


@pytest.fixture
def collector(monkeypatch: pytest.MonkeyPatch) -> types.ModuleType:
    """Load the collector with stubbed AWS libraries so no AWS access is needed."""
    boto3 = types.ModuleType("boto3")
    boto3.client = lambda *args, **kwargs: None
    exceptions = types.ModuleType("botocore.exceptions")
    exceptions.ClientError = type("ClientError", (Exception,), {})
    monkeypatch.setitem(sys.modules, "boto3", boto3)
    monkeypatch.setitem(sys.modules, "botocore", types.ModuleType("botocore"))
    monkeypatch.setitem(sys.modules, "botocore.exceptions", exceptions)
    spec = importlib.util.spec_from_file_location("collector_under_test", SOURCE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.mark.parametrize("field", ["Note", "Information"])
def test_quota_stops_run_without_writing_or_leaking_key(collector: types.ModuleType, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture, field: str) -> None:
    """A quota notice stops the run, writes nothing, skips Glue and keeps the key out of the log."""
    calls: list[str] = []
    writes: list[str] = []
    glue: list[int] = []

    def fake_fetch(ticker: str, api_key: str, outputsize: str) -> dict[str, object]:
        calls.append(ticker)
        return {field: f"Rate limit reached for API key {api_key}"}

    monkeypatch.setenv("ALPHAVANTAGE_API_KEY", KEY)
    monkeypatch.setenv("BUCKET", "test-bucket")
    monkeypatch.setattr(collector, "object_exists", lambda bucket, key: False)
    monkeypatch.setattr(collector, "fetch_daily", fake_fetch)
    monkeypatch.setattr(collector, "write_rows", lambda bucket, key, rows: writes.append(key))
    monkeypatch.setattr(collector, "start_indicators_job", glue.append)

    with pytest.raises(RuntimeError, match="Collector failed"):
        collector.lambda_handler({"tickers": ["AAPL", "MSFT"]}, None)

    assert calls == ["AAPL"]
    assert not writes
    assert not glue
    assert KEY not in caplog.text
