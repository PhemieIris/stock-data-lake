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

## 6. Current status (2026-12-10)

Week 1 runs 2026-12-08 to 2026-12-11. The week 1 report is due 2026-12-11.

Done:
- Assignment analysis, 4-week roadmap, week 1 plan.
- Alpha Vantage selected; Terms of Service reviewed (docs/04-data-source.md).
- Repository skeleton and documentation set created.
- local/test_api.py written and its offline self-test passes.
- Learner Lab confirmed available.

Not yet confirmed as done (verify and tick in docs/02-week1-plan.md):
- Alpha Vantage API key obtained and test_api.py run against the live API.
- Git repository created and pushed.
- Architecture diagram drawn.
- Worklog entries with real hours for each day.

Not started:
- local/collector.py and local/indicators.py.
- AWS foundation in Learner Lab (docs/07-aws-foundation.md).

## 7. Next actions

1. Obtain the API key, run local/test_api.py, capture the output as evidence.
2. Complete the AWS foundation steps and capture screenshots (Account ID, Region, time).
3. Create and push the Git repository; confirm .env and data/ are not tracked.
4. Draw the architecture diagram and export it to docs/report/.
5. Write local/collector.py and local/indicators.py if time allows.
6. Fill every worklog with real hours and update docs/ai-usage-log.md.
7. Submit the week 1 report before the deadline.

## 8. Working conventions

- Responses to the student are in Vietnamese in chat; files in the repository are in English.
- Record every AI-assisted piece of code in docs/ai-usage-log.md.
- When a major decision changes, update sections 3 and 6 of this file.
