-- Athena DDL for the curated indicators table. Replace <bucket> with the real bucket name before running.
-- Run each statement separately in the Athena query editor.

CREATE DATABASE IF NOT EXISTS stock_data_lake;

CREATE EXTERNAL TABLE IF NOT EXISTS stock_data_lake.indicators (
  trade_date date,
  close double,
  sma_20 double,
  sma_50 double,
  rsi_14 double,
  ema_12 double,
  ema_26 double,
  macd double,
  macd_signal double,
  macd_hist double
)
PARTITIONED BY (ticker string)
STORED AS PARQUET
LOCATION 's3://<bucket>/curated/indicators/'
TBLPROPERTIES (
  'projection.enabled' = 'true',
  'projection.ticker.type' = 'enum',
  'projection.ticker.values' = 'AAPL,MSFT,GOOGL,AMZN,TSLA',
  'storage.location.template' = 's3://<bucket>/curated/indicators/ticker=${ticker}/'
);
