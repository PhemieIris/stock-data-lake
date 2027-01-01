# Risks and Cost

## Risks

| Risk | Mitigation |
|---|---|
| Learner Lab session or budget runs out | Keep code in Git, tag resources, stop or delete after each session, check the budget indicator |
| Alpha Vantage daily quota exhausted | Five tickers only, cache fetched data, single backfill, inspect Note and Information fields |
| Licence misuse | Personal non-commercial use only, private bucket, no public data redistribution (docs/03-data-source.md) |
| Glue cost | Smallest capacity, Python Shell, no looping jobs |
| No data on weekends and holidays | Collector handles empty results without raising an error |
| Indicators NULL due to short history | Backfill at least 50 sessions before running the Glue job |
| Cannot explain code at the oral exam | Compute RSI and MACD by hand once, log AI usage immediately |
| Late submission | Submit well before the deadline |

## Cost (updated as of 2027-01-01, Week 4)

| Service | Saving approach | Actual cost |
|---|---|---|
| Lambda | On-demand / scheduled once per day (`stock-collector`), 128–256 MB, no VPC, EventBridge rule kept `DISABLED` outside tests | $0.00 (Free Tier / negligible) |
| S3 | Single bucket (`stock-lake-haduyanh-001`), Snappy Parquet in curated zone, lifecycle rules on raw/athena-results | $0.00 (Free Tier / negligible) |
| Glue | Python Shell (`stock-indicators`) at smallest capacity (`0.0625 DPU`), on-demand only, no Glue Crawler; added PNG chart rendering step (`matplotlib`, pinned with `numpy<2,pandas<2.2,pyarrow<16`) | Negligible (no per-service breakdown in Learner Lab panel) |
| Athena | Dedicated workgroup `stock-lake-wg` (10 MB per-query scan limit), partition projection (`dt`, `ticker`), and Parquet columnar scan (`19.62 KB` scanned on signal query) | $0.00 (negligible) |
| SNS | Two topics (`stock-signals` for conditional signal digests, `stock-ops-alarms` for operational failures), single owner email subscription | $0.00 (Free Tier / negligible) |
| CloudWatch Logs | 7-day log retention on `/aws/lambda/stock-collector`, `/aws/lambda/stock-alerter`, `/aws-glue/python-jobs/output`, and `/aws-glue/python-jobs/error` | $0.00 (Free Tier / negligible) |
| CloudWatch Alarms | 2 standard metric alarms (`stock-collector-errors`, `stock-alerter-errors`, `Errors >= 1`, 5-min period) | $0.00 (Free Tier; 10 alarms free) |
| CloudFormation | IaC templates (`iac/foundation.yaml`, `iac/pipeline.yaml`); test stack (`cfn`) existed only within one session and was deleted after verification | $0.00 (no charge for CloudFormation stacks) |
| **Total** | **Learner Lab budget panel (`docs/evidence/20270101-lab-budget-end.png`, captured 2027-01-01 06:17 VN)** | **$0.1 of $50 used** |

Budget panel on 2027-01-01 (06:17 VN, end of Week 4 E2E test): $0.1 of $50 used (`docs/evidence/20270101-lab-budget-end.png`). Previous readings: $0.1 (2026-12-31, `docs/evidence/20261231-lab-budget-start.png`), $0 (2026-12-18, 2026-12-29). All project AWS resources in `us-east-1` were deleted on `2027-01-01 07:41 UTC` (`docs/evidence/20270101-cleanup-audit.png`). The panel does not show a per-service breakdown and may lag.
