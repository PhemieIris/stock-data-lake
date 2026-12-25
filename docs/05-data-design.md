# Data Design

## S3 layout (Hive-style partitions)

```
s3://<bucket>/raw/prices/dt=2026-12-10/ticker=AAPL/data.json
s3://<bucket>/curated/indicators/ticker=AAPL/part-0000.parquet
s3://<bucket>/curated/charts/ticker=AAPL/latest.png
s3://<bucket>/athena-results/
```

## Raw schema (JSON Lines)

Each raw file (`data.json`) is stored in **JSON Lines** format (one JSON object per trading day per line). The partition keys `dt` (collection date, UTC) and `ticker` live only in the Hive-style S3 path and are not repeated as fields inside the file.

| Column | Type | Notes |
|---|---|---|
| trade_date | date | trading day (`YYYY-MM-DD`) |
| open, high, low, close | double | |
| volume | bigint | |

## Curated schema (tentative)

| Column | Type |
|---|---|
| ticker, trade_date, close | |
| sma_20, sma_50 | double |
| rsi_14 | double |
| ema_12, ema_26, macd, macd_signal, macd_hist | double |

## Indicator formulas

- SMA(n): mean of the last n closes
- EMA(n): EMA_t = alpha * close_t + (1 - alpha) * EMA_{t-1}, with alpha = 2 / (n + 1)
- RSI(14), Wilder: RS = avg_gain / avg_loss, RSI = 100 - 100 / (1 + RS), with Wilder smoothing (alpha = 1/14)
- MACD = EMA12 - EMA26; signal = EMA9 of MACD; histogram = MACD - signal

## Alert conditions (tentative)

- RSI above 70: overbought; RSI below 30: oversold
- MACD crossing above its signal line: bullish; crossing below: bearish

## Validation

local/indicators.py (pandas) is the reference. Compare its output with the Glue Parquet output; differences should only be rounding.
SMA50 needs at least 50 sessions and MACD at least 26; use 35 or more for a stable MACD.
