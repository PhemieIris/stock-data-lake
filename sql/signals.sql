-- Workgroup: stock-lake-wg. Signal queries on stock_data_lake.indicators. Run each statement separately

-- Q1: preview rows with partition pruning on one ticker
SELECT ticker, trade_date, close, sma_20, sma_50, rsi_14, macd, macd_signal, macd_hist
FROM stock_data_lake.indicators
WHERE ticker = 'AAPL'
ORDER BY trade_date DESC
LIMIT 10;

-- Q2: latest RSI status per ticker
WITH ranked AS (
  SELECT ticker, trade_date, close, rsi_14,
         row_number() OVER (PARTITION BY ticker ORDER BY trade_date DESC) AS rn
  FROM stock_data_lake.indicators
)
SELECT ticker, trade_date, close, round(rsi_14, 2) AS rsi_14,
       CASE WHEN rsi_14 > 70 THEN 'overbought' WHEN rsi_14 < 30 THEN 'oversold' ELSE 'neutral' END AS rsi_status
FROM ranked
WHERE rn = 1
ORDER BY ticker;

-- Q3: every day with RSI above 70 or below 30 (an empty result is valid)
SELECT ticker, trade_date, close, round(rsi_14, 2) AS rsi_14,
       CASE WHEN rsi_14 > 70 THEN 'overbought' ELSE 'oversold' END AS rsi_signal
FROM stock_data_lake.indicators
WHERE rsi_14 > 70 OR rsi_14 < 30
ORDER BY ticker, trade_date;

-- Q4: MACD crossing its signal line (histogram changes sign)
WITH lagged AS (
  SELECT ticker, trade_date, close, macd, macd_signal, macd_hist,
         lag(macd_hist) OVER (PARTITION BY ticker ORDER BY trade_date) AS prev_hist
  FROM stock_data_lake.indicators
  WHERE macd_signal IS NOT NULL
)
SELECT ticker, trade_date, round(close, 2) AS close, round(macd, 4) AS macd, round(macd_signal, 4) AS macd_signal,
       CASE WHEN prev_hist < 0 AND macd_hist >= 0 THEN 'bullish' ELSE 'bearish' END AS macd_signal_type
FROM lagged
WHERE (prev_hist < 0 AND macd_hist >= 0) OR (prev_hist > 0 AND macd_hist <= 0)
ORDER BY ticker, trade_date;
