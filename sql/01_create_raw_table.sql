CREATE DATABASE IF NOT EXISTS stock_data_lake;

CREATE EXTERNAL TABLE IF NOT EXISTS stock_data_lake.raw_prices (
    trade_date STRING,
    open DOUBLE,
    high DOUBLE,
    low DOUBLE,
    close DOUBLE,
    volume BIGINT
)
PARTITIONED BY (
    dt STRING,
    ticker STRING
)
ROW FORMAT SERDE 'org.openx.data.jsonserde.JsonSerDe'
WITH SERDEPROPERTIES (
    'ignore.malformed.json' = 'true'
)
LOCATION 's3://stock-lake-haduyanh-001/raw/prices/'
TBLPROPERTIES (
    'projection.enabled' = 'true',
    'projection.dt.type' = 'date',
    'projection.dt.format' = 'yyyy-MM-dd',
    'projection.dt.range' = '2026-12-01,NOW',
    'projection.dt.interval' = '1',
    'projection.dt.interval.unit' = 'DAYS',
    'projection.ticker.type' = 'enum',
    'projection.ticker.values' = 'AAPL,MSFT,GOOGL,AMZN,TSLA',
    'storage.location.template' = 's3://stock-lake-haduyanh-001/raw/prices/dt=${dt}/ticker=${ticker}/'
);
