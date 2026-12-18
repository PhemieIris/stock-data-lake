# CONTEXT - Stock Market Data Lake

Single-page summary of the project. Paste it at the start of a new AI session or reread it when returning to the project. Update sections 6 and 7 at the end of every work session.

## 1. Project

- Course: Cloud Computing, term 2, semester 1, 2026-2027. Supervisor: Huynh Xuan Phung.
- Topic: Stock Market Data Lake: Collection, Storage, and Technical Indicators (Data and Analytics group).
- Goal: collect public stock prices on a schedule, store them in a data lake, compute MA, RSI and MACD.
- Expected output: scheduled Lambda collection to S3 partitioned by day and ticker; Glue job computing indicators; Athena queries; charts and conditional SNS alerts.
- Team: 1 student (Elysia). Background: second-year IT student, comfortable with C# and SQL Server, new to AWS and Python data work.

## 2. Hard constraints

- Services: Lambda, EventBridge, S3, Glue, Athena, SNS, plus CloudWatch for monitoring.
- Regions: us-east-1 or us-west-2 only. Use LabRole / LabInstanceProfile. Do not create IAM users or roles.
- Public data sources only, in compliance with their terms.
- Tag resources with Project and Owner. Stop or delete resources after each session. Report final cost.
- At least 8 hours per week and a weekly worklog with role and hours.
- AI use is allowed but AI-assisted parts must be stated, and every configuration and line of code must be explainable at the oral exam.
- Evidence: screenshots showing Account ID, Region and time; source and templates in Git; report and architecture diagram; demo video of at most 10 minutes.

## 3. Decisions

| # | Decision | Date |
|---|---|---|
| D1 | Work solo | 2026-12-08 |
| D2 | Data source: Alpha Vantage (free tier, personal non-commercial use; see docs/04-data-source.md) | 2026-12-08 |
| D3 | Learner Lab is now available; AWS work can start | 2026-12-10 |
| D4 | Documentation and code comments in English; code files have one header comment and no inline comments | 2026-12-10 |

## 4. Proposals (not yet confirmed)

- Five tickers: AAPL, MSFT, GOOGL, AMZN, TSLA; end-of-day data, once per day.
- Glue job as Python Shell with pandas.
- Charts rendered with matplotlib and written to S3 as PNG.
- Alert rules: RSI above 70 or below 30; MACD crossing its signal line.
- Compute indicators ourselves instead of using Alpha Vantage indicator endpoints.
- CloudFormation for IaC, written incrementally from week 2.

## 5. Architecture summary

```
EventBridge (cron) -> Lambda collector -> S3 raw (dt=/ticker=)
                                             |
                          Glue Crawler / Data Catalog -> Glue Job (MA, RSI, MACD)
                                             |
                                   S3 curated (Parquet)
                                             |
                      Athena -> charts   and   Lambda alerter -> SNS -> email
```

Details: docs/03-architecture.md.

## 6. Current status (2026-12-18)

Week 2 runs 2026-12-14 to 2026-12-18. All Week 2 features (F0 to F6) are complete:
- F0: `local/indicators.py` implemented; sample CSVs, charts, and hand calculation (`docs/evidence/indicators/hand-calc.md`) committed.
- F1: `lambda/collector/lambda_function.py` deployed as `stock-collector` in `us-east-1` (`LabRole`, no VPC, 7-day log retention) with EventBridge rule `stock-collector-daily` (tested and left `DISABLED`).
- F2: Historical backfill (~100 sessions per ticker for AAPL, MSFT, GOOGL, AMZN, TSLA) landed in S3; `outputsize=full` verified as premium-only in `docs/04-data-source.md`.
- F3: Athena database `stock_data_lake` and external table `raw_prices` created with partition projection (`sql/01_create_raw_table.sql`, `sql/02_query_raw_samples.sql`).
- F4: AWS Glue Python Shell job `stock-indicators` (`glue/indicators_job.py`) deployed and run, writing Snappy Parquet to `curated/indicators/ticker=XXX/part-0000.parquet`.
- F5: Validation (`local/validate.py`, `docs/evidence/indicators/validation.md`) passed across all 5 tickers (max abs diff <= 5.00e-07); Athena curated table (`sql/curated_indicators.sql`) and signal queries (`sql/signals.sql`) verified.
- F6: Ruff lint errors reduced from 65 to 0; offline unit tests added (`tests/test_indicators.py`); docs, AI usage log, cost log (`$0 of $50`), and clean end-of-session audit completed.

## 7. Next actions (Week 3)

1. Create SNS topic and email subscription; implement and deploy the Lambda alerter for RSI (>70 / <30) and MACD crossings.
2. Configure a dedicated Athena workgroup with scan limits and automated chart generation to S3.
3. Add CloudWatch alarms/monitoring and perform a security and cost review.
4. Capture core infrastructure as CloudFormation templates in `iac/` validated with `cfn-lint`.

## 8. Working conventions

- Responses to the student are in Vietnamese in chat; files in the repository are in English.
- Record every AI-assisted piece of code in docs/ai-usage-log.md.
- When a major decision changes, update sections 3 and 6 of this file.
