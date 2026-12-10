# Local Scripts

- `test_api.py`: Alpha Vantage smoke test (verifies API key, response structure, and offline parsing self-test).
- `collector.py`: Fetches `TIME_SERIES_DAILY` from Alpha Vantage for each configured ticker and writes partitioned JSON Lines files to `data/raw/prices/dt=YYYY-MM-DD/ticker=XXX/data.json` (fields: `trade_date`, `open`, `high`, `low`, `close`, `volume`; `dt` and `ticker` live in the Hive partition path only). Skips existing files by default to protect free-tier quota (use `--force` to overwrite), retries transient errors with backoff, and stops immediately on quota responses. Run with `uv run python local/collector.py`.
- `indicators.py`: (planned) Will compute SMA, RSI and MACD with pandas as the local reference for the Glue job.
