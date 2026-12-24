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

## Cost (updated as of 2026-12-18, end of Week 2)

| Service | Saving approach | Actual cost |
|---|---|---|
| Lambda | On-demand / scheduled once per day (`stock-collector`), 128–256 MB, no VPC, EventBridge rule kept `DISABLED` outside tests | $0.00 (Free Tier / negligible) |
| S3 | Single bucket (`stock-lake-haduyanh-001`), Snappy Parquet in curated zone, lifecycle rules on raw/athena-results | $0.00 (Free Tier / negligible) |
| Glue | Python Shell (`stock-indicators`) at smallest capacity (`0.0625 DPU`), on-demand only, no Glue Crawler | $0.00 (negligible; rounded to $0 in Learner Lab panel) |
| Athena | Dedicated workgroup `stock-lake-wg` (10 MB per-query scan limit), partition projection (`dt`, `ticker`), and Parquet columnar scan (`19.62 KB` scanned on signal query) | $0.00 (negligible) |
| CloudWatch | 7-day log retention on `/aws/lambda/stock-collector` and `/aws-glue/python-jobs/output` | $0.00 (Free Tier / negligible) |
| **Total** | **Learner Lab budget panel (`docs/evidence/20261218-lab-budget-end.png`)** | **$0 of $50 used** |
