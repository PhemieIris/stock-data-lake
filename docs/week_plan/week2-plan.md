# Week 2 Plan and Status (2026-12-14 to 2026-12-18)

Report due: 2026-12-18. The plan is organised by feature, not by day.

Checkpoint (from docs/01-roadmap.md): data lands in S3 automatically, Glue produces correct indicators, Athena queries work.

## Supervisor feedback after week 1

- Continue the plan: complete the data pipeline and add technical indicators; commit regularly during the week.
- For every finished item, put the matching commit link in the report.
- Store indicator results (sample data and charts) in the repository.

## Carry-over from week 1

- local/indicators.py was not done.
- 65 baseline Ruff errors remain.
- Two verification items in docs/04-data-source.md are still empty: `outputsize=full` result and observed daily request limit.

## Deliverables

1. Worklog with role, hours and AI-assisted parts (at least 8 hours in the week), with the commit hash of every finished item
2. Lambda collector with an EventBridge schedule, and a backfill of the five tickers in S3
3. Raw table queryable in Athena
4. Glue job producing SMA20, SMA50, RSI14 and MACD as Parquet, validated against the local reference
5. Indicator sample data and charts stored in the repository
6. Evidence screenshots showing Account ID, Region and time
7. Week 2 report with a commit link per finished item

## Status check

Status is derived from the worklog. Tick an item only when its evidence exists.

| #   | Feature                                   | Status      | Evidence                                                                          |
| --- | ----------------------------------------- | ----------- | --------------------------------------------------------------------------------- |
| F0  | Local reference indicators                | Done        | local/indicators.py, docs/evidence/indicators/ (sample CSV, charts, hand-calc.md) |
| F1  | Lambda collector and EventBridge schedule | Done        | Lambda config, manual and scheduled run logs, EventBridge rule screenshots        |
| F2  | Historical backfill                       | Not started | S3 partition listing, docs/04-data-source.md                                      |
| F3  | Glue Data Catalog and Athena on raw data  | Not started | Athena table and query screenshots, deduplication note                            |
| F4  | Glue job for indicators                   | Not started | Glue job config and run screenshots, S3 curated Parquet                           |
| F5  | Validation and Athena on indicators       | Not started | docs/evidence/indicators/validation.md, Athena signal query screenshot            |
| F6  | Engineering housekeeping                  | Not started | Ruff error count before and after, docs/ai-usage-log.md                           |

## Features

### F0. Local reference indicators

- Write `local/indicators.py` (pandas): SMA20, SMA50, RSI14 (Wilder), EMA12, EMA26, MACD, signal, histogram, following docs/05-data-design.md.
- Run it on real data from `local/collector.py`.
- Save sample CSV output and charts (price with SMA, RSI, MACD) under `docs/evidence/indicators/`.
- Compute RSI and MACD by hand once for one ticker.
- Output becomes the reference for F5.

Done when: CSV and charts are committed and the hand calculation matches.

### F1. Lambda collector and EventBridge schedule

- Port `local/collector.py` to a Lambda function writing `raw/prices/dt=YYYY-MM-DD/ticker=XXX/data.json` (JSON Lines).
- API key from an environment variable; never committed. Check whether the code needs packaging beyond the standard library.
- Constraints from docs/07-aws-foundation.md: no VPC, 128 to 256 MB, timeout under 60 seconds, reserved concurrency 1, log retention 7 days, LabRole only, tags Project and Owner.
- EventBridge Rule with a cron after market close, created DISABLED; enable for a test, then disable again.
- Test cases: manual run, scheduled run, empty result (weekend), Note or Information field from quota.

Done when: a scheduled run writes partitions to S3 and the CloudWatch log shows success.

### F2. Historical backfill

- One backfill for the five tickers with `outputsize=compact` (about 100 sessions, enough for SMA50 and MACD).
- Test `outputsize=full` on one ticker; record the result and the observed daily request limit in docs/04-data-source.md.
- Stay inside the free quota; cache responses.

Done when: all five tickers have at least 50 sessions in S3 and the two verification items are filled in.

### F3. Glue Data Catalog and Athena on raw data

- Choose one: Glue Crawler (10-minute minimum per run) or `CREATE EXTERNAL TABLE` with partition projection in Athena (cheaper, preferred).
- Run sample queries on the raw table.
- Each run of the collector writes a `dt=` partition that repeats earlier `trade_date` rows, so downstream steps must deduplicate by `(ticker, trade_date)` and keep the latest `dt`.

Done when: Athena returns raw rows for each ticker and the screenshot is saved.

### F4. Glue job for indicators

- Python Shell at the smallest size, on-demand only.
- Steps: read raw, deduplicate, compute SMA20, SMA50, RSI14, MACD, write `curated/indicators/ticker=XXX/*.parquet`.
- Verify that the Python Shell environment has pandas and pyarrow; add them through job parameters if missing.
- Reuse the calculation logic from F0 where possible and make sure every line can be explained at the oral exam.

Done when: Parquet files exist for all five tickers.

### F5. Validation and Athena on indicators

- Compare Glue output with the F0 reference CSV; differences should only be rounding.
- Create the curated table in Athena and run signal queries (RSI above 70 or below 30, MACD crossings).
- Save the comparison result and query screenshots in the repository.

Done when: validation passes and Athena queries run on both raw and curated tables.

### F6. Engineering housekeeping

- Reduce the 65 Ruff errors incrementally.
- Run the end-of-session audit every session and record the spend in the worklog.
- Fix documentation inconsistencies (see the list below).
- Fill the "What I did" column in docs/ai-usage-log.md for the empty rows.

## Remaining tasks

- All features F1 to F6 above.
- Commit F0 and write its hash into the worklog.
- Documentation fixes:
  - docs/02-week1-plan.md: `local/collector.py` is marked "Not started" but is done.
  - docs/01-roadmap.md: stray text `[wait]` on the collector and indicators line.
  - docs/worklog/week-01.md: self-review says 9.1 hours; the session table totals 8.8 hours. Add commit hashes to items after the first.
  - docs/04-data-source.md: duplicated `evidence/evidence/` in the screenshot path.
  - docs/evidence: two files end in `.png.png`.

## Working rules

- Small commits per feature, at least one or two per feature; write the commit hash into the worklog as soon as an item is finished.
- Evidence screenshots show Account ID, Region and time.
- Log AI usage the same day.

## Week 2 report outline

Do not repeat what the week 1 report already covered (requirements, data source and Terms review, architecture and diagram, S3 foundation, local collector, CI setup).

1. Supervisor feedback and how it was addressed.
2. Progress table F0 to F6: status and commit link per item.
3. Results: Lambda and EventBridge evidence, real partition layout in S3, backfill outcome, Athena query screenshots, Glue versus local comparison, sample data and charts with repository paths.
4. Technical findings: `outputsize=full` result, observed request limit, deduplication across partitions.
5. Problems and solutions.
6. Cost for the week (budget screenshots, update docs/06-risks-and-cost.md).
7. Week 1 carry-over resolved (indicators.py, Ruff errors).
8. AI-assisted parts and updated ai-usage-log.md.
9. Week 3 plan: SNS and alerter Lambda, Athena workgroup, automatic charts to S3, CloudWatch alarms, security review, IaC.
