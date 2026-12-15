# Hand Calculation: RSI14 and EMA12 (AAPL)

Purpose: show that the first RSI14 and EMA12 values produced by `local/indicators.py` can be reproduced by hand.

- Ticker: AAPL
- Source: raw daily closes, `data/raw/prices/dt=2026-12-10/` and `dt=2026-12-15/`, deduplicated by `(ticker, trade_date)` keeping the latest `dt`
- Series: 103 sessions, 2026-07-21 to 2026-12-14; session 1 is 2026-07-21
- Reference code: `local/indicators.py` (`compute_rsi`, `compute_ema`)
- Only the first 15 closes are needed for the first RSI14 and the first 12 for EMA12, so the result does not depend on how much later history is loaded.

## RSI14 (Wilder)

Definitions: `change = close_t - close_(t-1)`, `gain = max(change, 0)`, `loss = max(-change, 0)`.

First average (session 15) is the simple mean of the first 14 gains and losses. Later sessions use `avg_t = (avg_(t-1) * 13 + current) / 14`. Then `RS = avg_gain / avg_loss` and `RSI = 100 - 100 / (1 + RS)`.

| #   | Date       | Close  | Change  | Gain      | Loss      |
| --- | ---------- | ------ | ------- | --------- | --------- |
| 0   | 2026-07-21 | 327.74 |         |           |           |
| 1   | 2026-07-22 | 325.89 | -1.85   | 0.00      | 1.85      |
| 2   | 2026-07-23 | 321.66 | -4.23   | 0.00      | 4.23      |
| 3   | 2026-07-24 | 333.02 | +11.36  | 11.36     | 0.00      |
| 4   | 2026-07-27 | 336.91 | +3.89   | 3.89      | 0.00      |
| 5   | 2026-07-28 | 340.08 | +3.17   | 3.17      | 0.00      |
| 6   | 2026-07-29 | 338.19 | -1.89   | 0.00      | 1.89      |
| 7   | 2026-07-30 | 333.43 | -4.76   | 0.00      | 4.76      |
| 8   | 2026-07-31 | 308.91 | -24.52  | 0.00      | 24.52     |
| 9   | 2026-08-03 | 303.42 | -5.49   | 0.00      | 5.49      |
| 10  | 2026-08-04 | 309.38 | +5.96   | 5.96      | 0.00      |
| 11  | 2026-08-05 | 311.00 | +1.62   | 1.62      | 0.00      |
| 12  | 2026-08-06 | 312.41 | +1.41   | 1.41      | 0.00      |
| 13  | 2026-08-07 | 313.33 | +0.92   | 0.92      | 0.00      |
| 14  | 2026-08-10 | 308.26 | -5.07   | 0.00      | 5.07      |
|     |            |        | **Sum** | **28.33** | **47.81** |

First RSI (2026-08-10, session 15):

```
avg_gain = 28.33 / 14 = 2.0236
avg_loss = 47.81 / 14 = 3.4150
RS       = 2.0236 / 3.4150 = 0.5926
RSI      = 100 - 100 / (1 + 0.5926) = 37.21
```

Next RSI (2026-08-11, close 304.91, change -3.35, gain 0.00, loss 3.35):

```
avg_gain = (2.0236 * 13 + 0.00) / 14 = 1.8790
avg_loss = (3.4150 * 13 + 3.35) / 14 = 3.4104
RS       = 0.5510
RSI      = 100 - 100 / (1 + 0.5510) = 35.52
```

## EMA12

Definitions: `alpha = 2 / (12 + 1) = 0.153846`, `EMA_t = alpha * close_t + (1 - alpha) * EMA_(t-1)`, seeded with the first close. The value is published from session 12.

| Session | Date       | Close  | EMA12             |
| ------- | ---------- | ------ | ----------------- |
| 1       | 2026-07-21 | 327.74 | 327.740000 (seed) |
| 2       | 2026-07-22 | 325.89 | 327.455385        |
| 3       | 2026-07-23 | 321.66 | 326.563787        |
| 4       | 2026-07-24 | 333.02 | 327.557051        |
| 5       | 2026-07-27 | 336.91 | 328.995966        |
| 6       | 2026-07-28 | 340.08 | 330.701202        |
| 7       | 2026-07-29 | 338.19 | 331.853325        |
| 8       | 2026-07-30 | 333.43 | 332.095890        |
| 9       | 2026-07-31 | 308.91 | 328.528830        |
| 10      | 2026-08-03 | 303.42 | 324.665933        |
| 11      | 2026-08-04 | 309.38 | 322.314251        |
| 12      | 2026-08-05 | 311.00 | 320.573597        |

Example, session 2: `0.153846 * 325.89 + 0.846154 * 327.74 = 327.4554`.

## Comparison with the program output

| Item              | Hand result | Program result |
| ----------------- | ----------- | -------------- |
| RSI14, 2026-08-10 | 37.21       | 37.207775      |
| RSI14, 2026-08-11 | 35.52       | 35.524539      |
| EMA12, 2026-08-05 | 320.5736    | 320.573597     |

The program values come from `local/indicators.py` run on the same 103-session AAPL series. Differences are rounding only.

Data source: Alpha Vantage, personal non-commercial use. Only the closing prices needed to reproduce the calculation are shown.
