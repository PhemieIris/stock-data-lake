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
| D2 | Data source: Alpha Vantage (free tier, personal non-commercial use; see docs/03-data-source.md) | 2026-12-08 |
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

Details: docs/02-architecture.md.

## 6. Current status (2027-01-01)

Weeks 1–4 implementation, testing, reporting, and demo video recording are complete:
- **Week 1–2 (F0–F6):** S3 foundation, Alpha Vantage collector (`stock-collector`), Athena external tables with partition projection, Glue Python Shell ETL (`stock-indicators`) validated against `local/indicators.py` (max abs diff <= 5.00e-07), and curated/signal SQL queries.
- **Week 3 (G0–G7):** SNS topics (`stock-signals`, `stock-ops-alarms`), Lambda alerter (`stock-alerter`) with live crossover email verification, Athena workgroup `stock-lake-wg` (10 MB scan limit), end-to-end pipeline wiring (`StartJobRun` -> `Glue Job State Change` -> alerter), CloudWatch alarms and 7-day log retention, Glue PNG charts to S3, CloudFormation IaC (`iac/foundation.yaml`, `iac/pipeline.yaml`) passing `cfn-lint` and a clean test redeploy/delete, and security review (`docs/07-security-review.md`).
- **Week 4 (H0–H5):** Per-ticker/per-`trade_date` alerter idempotency markers, API key redaction and quota unit tests (`20 passed`), failure-case tests (Glue failure, same-day re-run, duplicate alert prevention, quota exhausted), EventBridge Lambda resource-based permission fix, multi-day scheduled E2E testing (`docs/evidence/week4-e2e.md` — documented organisation SCP `kms:Decrypt` deny when lab session is inactive; full scheduled E2E passed on `2026-12-31 23:00 UTC` with active session), final report (`docs/report/final-report.docx`, `docs/report/week-04-report.md`), and demo video (3 takes). Total recorded spend: **`$0.1 of $50` used** (`2027-01-01`).

## 7. Next actions (Post-Week 4)

1. Confirm EventBridge rules (`stock-collector-daily`, `stock-glue-succeeded`) are `DISABLED` on AWS.
2. Update the demo video description (`PhemieIris/stock-data-lake`) and expand the 2 thin AI log rows on the submission system (H0).
3. Prepare for the oral exam (H6: Wilder RSI/EMA/MACD hand-calc, dedup/partition projection/idempotency, `iac/*.yaml` parameters).
4. After confirming with the supervisor, run AWS resource cleanup (H7) and capture the final audit and cost screenshot.

## 8. Working conventions

- Responses to the student are in Vietnamese in chat; files in the repository are in English.
- Record every AI-assisted piece of code in docs/ai-usage-log.md.
- When a major decision changes, update sections 3 and 6 of this file.
