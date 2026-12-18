# Validation: Glue Output vs Local Reference

- Generated: 2026-12-18 13:40 UTC
- Glue output: `data\curated\glue` (Parquet, one file per ticker)
- Local reference: `data\curated\indicators_local_s3.csv` (`local/indicators.py`, values rounded to 6 decimals)
- Tolerance: 1e-06 absolute difference per value
- Overall result: **PASS**

| Ticker | Glue rows | Local rows | Rows on one side only | Null mismatches | Max abs diff | Worst column | Result |
|---|---|---|---|---|---|---|---|
| AAPL | 100 | 100 | 0 | 0 | 5.00e-07 | rsi_14 | PASS |
| AMZN | 100 | 100 | 0 | 0 | 5.00e-07 | rsi_14 | PASS |
| GOOGL | 100 | 100 | 0 | 0 | 4.98e-07 | macd_signal | PASS |
| MSFT | 100 | 100 | 0 | 0 | 4.97e-07 | rsi_14 | PASS |
| TSLA | 100 | 100 | 0 | 0 | 5.00e-07 | ema_12 | PASS |

The local CSV stores 6 decimals, so differences up to about 5e-7 come from rounding only.
