"""Offline tests for the Lambda collector helpers."""

from __future__ import annotations

import importlib.util
import sys
import types
from pathlib import Path


def _ensure_boto_stubs() -> None:
    """Install minimal boto3/botocore stubs when running offline without AWS SDK installed."""
    existing = sys.modules.get("boto3")
    if existing is not None:
        if not hasattr(existing, "client"):
            existing.client = lambda *_args, **_kwargs: None
        return
    if importlib.util.find_spec("boto3") is not None:
        return
    boto3_mod = types.ModuleType("boto3")
    boto3_mod.client = lambda *_args, **_kwargs: None
    botocore_mod = types.ModuleType("botocore")
    exc_mod = types.ModuleType("botocore.exceptions")
    exc_mod.ClientError = type("ClientError", (Exception,), {})
    sys.modules.setdefault("boto3", boto3_mod)
    sys.modules.setdefault("botocore", botocore_mod)
    sys.modules.setdefault("botocore.exceptions", exc_mod)


_ensure_boto_stubs()
MODULE_PATH = Path(__file__).resolve().parents[1] / "lambda" / "collector" / "lambda_function.py"
SPEC = importlib.util.spec_from_file_location("collector_function", MODULE_PATH)
collector = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(collector)


def test_start_indicators_job_skips_when_no_new_files() -> None:
    """Zero newly written files returns skipped_no_new_data without calling AWS."""
    assert collector.start_indicators_job(0) == "skipped_no_new_data"
