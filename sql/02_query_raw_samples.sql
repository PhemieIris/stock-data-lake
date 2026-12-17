-- Query 1: Đếm số dòng và khoảng ngày của từng mã
SELECT
    ticker,
    dt,
    COUNT(*) AS row_count,
    MIN(trade_date) AS min_date,
    MAX(trade_date) AS max_date
FROM stock_data_lake.raw_prices
GROUP BY ticker, dt
ORDER BY ticker, dt DESC;

-- Query 2: Xem mẫu 10 dòng dữ liệu mới nhất
SELECT ticker, dt, trade_date, open, high, low, close, volume
FROM stock_data_lake.raw_prices
ORDER BY ticker, trade_date DESC
LIMIT 10;

-- Query 3: Loại bỏ trùng lặp (Deduplication) - giữ lại dt mới nhất
WITH ranked_prices AS (
    SELECT
        ticker,
        trade_date,
        open,
        high,
        low,
        close,
        volume,
        dt,
        ROW_NUMBER() OVER (
            PARTITION BY ticker, trade_date
            ORDER BY dt DESC
        ) AS rn
    FROM stock_data_lake.raw_prices
)
SELECT ticker, trade_date, open, high, low, close, volume, dt AS source_dt
FROM ranked_prices
WHERE rn = 1
ORDER BY ticker, trade_date DESC
LIMIT 20;
