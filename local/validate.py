"""Compare the Glue curated Parquet output with the local reference CSV and write a validation report."""

from __future__ import annotations

import argparse
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

VALUE_COLUMNS = ["close", "sma_20", "sma_50", "rsi_14", "ema_12", "ema_26", "macd", "macd_signal", "macd_hist"]


def load_glue(glue_dir: Path) -> pd.DataFrame:
    """Read every ticker=*/*.parquet file under the folder into one frame with a ticker column."""
    frames = []
    for path in sorted(glue_dir.glob("ticker=*/*.parquet")):
        frame = pd.read_parquet(path)
        frame["ticker"] = path.parent.name.split("=", 1)[1]
        frames.append(frame)
    if not frames:
        message = f"No Parquet files found under {glue_dir}"
        raise FileNotFoundError(message)
    result = pd.concat(frames, ignore_index=True)
    result["trade_date"] = pd.to_datetime(result["trade_date"])
    return result


def load_local(csv_path: Path) -> pd.DataFrame:
    """Read the local reference CSV."""
    return pd.read_csv(csv_path, parse_dates=["trade_date"])


def compare_ticker(glue: pd.DataFrame, local: pd.DataFrame, ticker: str, tolerance: float) -> dict[str, object]:
    """Compare one ticker: row sets, null patterns and the largest absolute difference per column."""
    left = glue[glue["ticker"] == ticker].set_index("trade_date")
    right = local[local["ticker"] == ticker].set_index("trade_date")
    shared = left.index.intersection(right.index)
    only_one_side = len(left.index.symmetric_difference(right.index))
    null_mismatch = 0
    worst_column = "-"
    worst_diff = 0.0
    for column in VALUE_COLUMNS:
        a = left.loc[shared, column]
        b = right.loc[shared, column]
        null_mismatch += int((a.isna() != b.isna()).sum())
        both = a.notna() & b.notna()
        diff = float((a[both] - b[both]).abs().max()) if both.any() else 0.0
        if diff > worst_diff:
            worst_column, worst_diff = column, diff
    passed = only_one_side == 0 and null_mismatch == 0 and worst_diff <= tolerance
    return {"ticker": ticker, "glue_rows": len(left), "local_rows": len(right), "only_one_side": only_one_side, "null_mismatch": null_mismatch, "max_diff": worst_diff, "worst_column": worst_column, "passed": passed}


def render_report(results: list[dict[str, object]], tolerance: float, glue_dir: Path, local_csv: Path) -> str:
    """Render the validation result as a Markdown report."""
    overall = all(item["passed"] for item in results)
    lines = [
        "# Validation: Glue Output vs Local Reference",
        "",
        f"- Generated: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}",
        f"- Glue output: `{glue_dir}` (Parquet, one file per ticker)",
        f"- Local reference: `{local_csv}` (`local/indicators.py`, values rounded to 6 decimals)",
        f"- Tolerance: {tolerance:g} absolute difference per value",
        f"- Overall result: **{'PASS' if overall else 'FAIL'}**",
        "",
        "| Ticker | Glue rows | Local rows | Rows on one side only | Null mismatches | Max abs diff | Worst column | Result |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for item in results:
        lines.append(f"| {item['ticker']} | {item['glue_rows']} | {item['local_rows']} | {item['only_one_side']} | {item['null_mismatch']} | {item['max_diff']:.2e} | {item['worst_column']} | {'PASS' if item['passed'] else 'FAIL'} |")
    lines += ["", "The local CSV stores 6 decimals, so differences up to about 5e-7 come from rounding only.", ""]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    """Run the comparison, write the report and return 0 on PASS or 1 on FAIL."""
    parser = argparse.ArgumentParser(description="Validate Glue Parquet output against the local reference CSV.")
    parser.add_argument("--glue-dir", type=Path, default=Path("data/curated/glue"), help="Folder holding ticker=XXX/part-0000.parquet files.")
    parser.add_argument("--local-csv", type=Path, default=Path("data/curated/indicators_local.csv"), help="Full local reference CSV.")
    parser.add_argument("--out-md", type=Path, default=Path("docs/evidence/indicators/validation.md"), help="Report path (committed).")
    parser.add_argument("--tolerance", type=float, default=1e-6, help="Allowed absolute difference per value.")
    args = parser.parse_args(argv)
    glue = load_glue(args.glue_dir)
    local = load_local(args.local_csv)
    tickers = sorted(set(glue["ticker"]) | set(local["ticker"]))
    results = [compare_ticker(glue, local, ticker, args.tolerance) for ticker in tickers]
    report = render_report(results, args.tolerance, args.glue_dir, args.local_csv)
    args.out_md.parent.mkdir(parents=True, exist_ok=True)
    args.out_md.write_text(report, encoding="utf-8")
    sys.stdout.write(report + "\n")
    return 0 if all(item["passed"] for item in results) else 1


if __name__ == "__main__":
    sys.exit(main())
