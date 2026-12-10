# Risks and Cost

## Risks

| Risk | Mitigation |
|---|---|
| Learner Lab session or budget runs out | Keep code in Git, tag resources, stop or delete after each session, check the budget indicator |
| Alpha Vantage daily quota exhausted | Five tickers only, cache fetched data, single backfill, inspect Note and Information fields |
| Licence misuse | Personal non-commercial use only, private bucket, no public data redistribution (docs/04-data-source.md) |
| Glue cost | Smallest capacity, Python Shell, no looping jobs |
| No data on weekends and holidays | Collector handles empty results without raising an error |
| Indicators NULL due to short history | Backfill at least 50 sessions before running the Glue job |
| Cannot explain code at the oral exam | Compute RSI and MACD by hand once, log AI usage immediately |
| Late submission | Submit well before the deadline |

## Cost (fill in during deployment)

| Service | Saving approach | Actual cost |
|---|---|---|
| Lambda | One run per day | |
| S3 | Parquet with compression, lifecycle rule | |
| Glue | Smallest capacity, few runs | |
| Athena | Partition pruning, Parquet | |
| CloudWatch | Limited log retention | |
| Total | | |
