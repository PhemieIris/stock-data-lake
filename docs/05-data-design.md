# Data Design

## S3 layout (Hive-style partitions)

```
s3://<bucket>/raw/prices/dt=2026-12-10/ticker=AAPL/data.json
s3://<bucket>/curated/indicators/ticker=AAPL/part-0000.parquet
s3://<bucket>/athena-results/
```

## Raw schema (tentative, confirm after the live API test)

| Column | Type | Notes |
|---|---|---|
| trade_date | date | trading day |
| open, high, low, close | double | |
| volume | bigint | |
| ticker | string | partition |
| dt | string | partition (collection date) |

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
