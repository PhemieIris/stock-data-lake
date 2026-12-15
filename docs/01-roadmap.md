# 4-Week Roadmap (solo)

Dates after week 1 are tentative; confirm against official deadlines.

## Priority order

Ingestion, Glue indicators, Athena, SNS, charts, IaC. If time runs out, cut from the end.

## Week 1 (2026-12-08 to 2026-12-11, report due 2026-12-11): design and foundation

Details: [00-week1-plan.md](week_plan/00-week1-plan.md)

- [x] Requirements analysis and roadmap
- [x] Data source selected (Alpha Vantage) and Terms of Service reviewed
- [x] Repository skeleton and documentation
- [x] API key obtained and live API test run
- [x] Git repository pushed
- [x] Architecture diagram
- [x] AWS foundation in Learner Lab (bucket, security, tags, evidence)
- [x] local/collector.py (stretch)
- [ ] local/indicators.py (stretch)
- [x] Worklogs

Checkpoint: diagram, repository, working local API test, S3 foundation with evidence.

## Week 2: core implementation on AWS

- [ ] Lambda collector (from local/collector.py) and EventBridge cron rule
- [ ] Backfill historical data (compact returns about 100 days; test whether full is available)
- [ ] Glue Crawler and Data Catalog for the raw table
- [ ] Glue job computing indicators, writing Parquet
- [ ] Validate against local/indicators.py

Checkpoint: data lands in S3 automatically, Glue produces correct indicators, Athena queries work.

## Week 3: integration, security, monitoring, automation

- [ ] Wire the pipeline: EventBridge, collector, Glue, alerter
- [ ] SNS topic, email subscription and alert conditions
- [ ] Athena workgroup and sample queries
- [ ] Charts for price, MA, RSI and MACD written to S3
- [ ] CloudWatch logs and alarms
- [ ] Security review (private bucket, encryption)
- [ ] IaC packaging and a clean redeploy test

Checkpoint: fully automatic end-to-end run and a real alert email.

## Week 4: testing, cost, cleanup, report

- [ ] Multi-day end-to-end test including failure cases (quota exhausted, weekend or holiday)
- [ ] Cost optimisation (Parquet, smallest Glue capacity, S3 lifecycle, log retention)
- [ ] Final evidence screenshots
- [ ] Report: architecture, design, results, cost, AI-assisted parts
- [ ] Demo video up to 10 minutes
- [ ] Oral exam preparation
- [ ] Resource cleanup and final cost summary

Checkpoint: report, video and repository complete; resources cleaned up.
