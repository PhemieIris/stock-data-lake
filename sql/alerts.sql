-- Workgroup: stock-lake-wg. Latest indicator row per ticker with the previous MACD histogram, as used by lambda/alerter (change the DATE literal to replay a day)

WITH ranked AS (
    SELECT
        ticker,
        CAST(trade_date AS DATE) AS trade_date,
        close,
        rsi_14,
        macd,
        macd_signal,
        macd_hist,
        LAG(macd_hist) OVER (PARTITION BY ticker ORDER BY CAST(trade_date AS DATE)) AS prev_macd_hist,
        ROW_NUMBER() OVER (PARTITION BY ticker ORDER BY CAST(trade_date AS DATE) DESC) AS rn
    FROM stock_data_lake.indicators
    WHERE CAST(trade_date AS DATE) <= DATE '2026-12-18' -- change this date to replay a day
)
SELECT ticker, CAST(trade_date AS VARCHAR) AS trade_date, close, rsi_14, macd, macd_signal, macd_hist, prev_macd_hist
FROM ranked
WHERE rn = 1
ORDER BY ticker;
