# Stock Market Data Lake

Serverless stock market data lake built on **AWS Learner Lab** (`us-east-1`) for the Cloud Computing course (Term 2, Semester 1, 2026–2027).

> **Quick Navigation:** [Overview & Architecture](#overview--pipeline-architecture) · [Current Progress](#current-progress) · [Repository Structure](#repository-structure--component-guide) · [Documentation](#documentation-index) · [Quick Start](#quick-start-local-development) · [AWS Constraints & Conventions](#aws-learner-lab-constraints--conventions)

- **Student:** Hà Duy Anh (24110072) — Solo (design, development, testing, reporting)
- **Supervisor:** Huỳnh Xuân Phụng
- **Data Source:** Alpha Vantage (`TIME_SERIES_DAILY`, Free tier)
- **Tracked Tickers:** `AAPL`, `MSFT`, `GOOGL`, `AMZN`, `TSLA`

---

## Overview & Pipeline Architecture

The project automates end-of-day stock price ingestion, partitioned data lake storage, technical indicator computation, SQL analytics, and conditional alerting:

```text
EventBridge (cron)
  └─▶ AWS Lambda (collector) ──▶ Alpha Vantage API
        └─▶ S3 Raw Zone: raw/prices/dt=YYYY-MM-DD/ticker=XXX/data.json (JSON Lines)
              ├─▶ Amazon Athena (External Table + Partition Projection, dedup by latest dt)
              └─▶ AWS Glue (Python Shell ETL: SMA20, SMA50, RSI14 Wilder, EMA12/26, MACD)
                    ├─▶ S3 Curated Zone: curated/indicators/ticker=XXX/*.parquet
                    ├─▶ S3 Charts: curated/charts/ticker=XXX/latest.png
                    └─▶ EventBridge (Glue SUCCEEDED) ──▶ Lambda Alerter ──▶ Athena (stock-lake-wg)
                          ├─▶ Amazon SNS (stock-signals) ──▶ Email digest
                          └─▶ S3 Alerts: alerts/dt=<trade_date>/ticker=XXX.json
```

- **Architecture specification:** [docs/02-architecture.md](docs/02-architecture.md)
- **Architecture diagram:** [docs/evidence/20261210-architecture-diagrams.webp](docs/evidence/20261210-architecture-diagrams.webp)
- **Data design & formulas:** [docs/04-data-design.md](docs/04-data-design.md)

---

## Current Progress

| Scope | Feature | Status | Key Artifacts |
| --- | --- | --- | --- |
| Week 1 | Requirements, roadmap, architecture, ToS review, S3 foundation, local collector, CI/Ruff | Done | [docs/learner_week_plan/week1-plan.md](docs/learner_week_plan/week1-plan.md), [docs/worklog/week-01.md](docs/worklog/week-01.md) |
| Week 2 (F0) | Local reference indicators (`SMA20`, `SMA50`, `RSI14`, `MACD`) + hand calculation | Done | `local/indicators.py`, `docs/evidence/indicators/` |
| Week 2 (F1) | AWS Lambda collector & EventBridge schedule | Done | `lambda/collector/lambda_function.py`, `docs/evidence/20261217-lambda-*.png` |
| Week 2 (F2) | Historical backfill (`outputsize=compact`) & `outputsize=full` check | Done | `docs/03-data-source.md`, `docs/evidence/20261217-s3-backfill-*.png` |
| Week 2 (F3) | Athena raw database & external table (partition projection + dedup queries) | Done | `sql/01_create_raw_table.sql`, `sql/02_query_raw_samples.sql` |
| Week 2 (F4–F6) | Glue indicator ETL, validation vs local reference, Athena curated/signals, housekeeping | Done | `glue/indicators_job.py`, `local/validate.py`, `sql/curated_indicators.sql`, `sql/signals.sql`, `tests/test_indicators.py` |
| Week 3 (G0–G7) | SNS topics, Lambda alerter, Athena workgroup, pipeline wiring, CloudWatch alarms, S3 charts, CloudFormation IaC, security review | Done | [docs/learner_week_plan/week3-plan.md](docs/learner_week_plan/week3-plan.md), [docs/report/week-03-report.md](docs/report/week-03-report.md), [docs/07-security-review.md](docs/07-security-review.md), `iac/` |
| Week 4 (H0–H7) | Multi-day end-to-end runs, failure-case tests, cost & evidence verification, final report, demo video, and full AWS cleanup (remaining: oral exam) | Done (except H6) | [docs/learner_week_plan/week4-plan.md](docs/learner_week_plan/week4-plan.md), [docs/evidence/week4-e2e.md](docs/evidence/week4-e2e.md), [docs/report/week-04-report.md](docs/report/week-04-report.md), [docs/report/Stock-Market-Data-Lake-Final-Report.docx](docs/report/Stock-Market-Data-Lake-Final-Report.docx), [docs/worklog/week-04.md](docs/worklog/week-04.md) |

---

## Repository Structure & Component Guide

```text
stock-data-lake/
├── README.md
├── CONTEXT.md                    # Project state, decisions, and next actions
├── AGENTS.md                     # Engineering quality-gate rules
├── pyproject.toml                # Python dependencies, Ruff & pytest configuration
├── .pre-commit-config.yaml       # Local pre-commit hooks
├── .env.example                  # Environment variable template (never commit .env)
├── local/                        # Offline/local scripts & indicator reference
│   ├── test_api.py               # Alpha Vantage smoke test & offline parser self-test
│   ├── collector.py              # Local partitioned JSON Lines collector
│   ├── indicators.py             # Pandas SMA/RSI/MACD reference & chart generator
│   └── validate.py               # Compare Glue Parquet output against local reference
├── lambda/                       # AWS Lambda functions
│   ├── collector/
│   │   └── lambda_function.py    # EventBridge -> Alpha Vantage -> S3 raw -> start Glue
│   └── alerter/
│       └── lambda_function.py    # EventBridge -> Athena signals -> SNS & S3 markers
├── sql/                          # Amazon Athena DDL & analytical queries
│   ├── 01_create_raw_table.sql   # stock_data_lake.raw_prices (partition projection)
│   ├── 02_query_raw_samples.sql  # Row counts, sample rows, and latest-dt deduplication
│   ├── curated_indicators.sql    # stock_data_lake.indicators (Parquet, partition projection)
│   ├── signals.sql               # RSI & MACD signal exploration queries (Q1–Q4)
│   └── alerts.sql                # Latest-row signal query used by stock-alerter
├── glue/                         # AWS Glue Python Shell ETL job
│   └── indicators_job.py         # Dedup raw prices, compute indicators, write Parquet & PNG charts
├── iac/                          # CloudFormation IaC templates & packaging
│   ├── foundation.yaml           # S3 bucket, SNS topics, Athena workgroup, Glue database
│   ├── pipeline.yaml             # Lambdas, Glue job, EventBridge rules, CloudWatch alarms
│   └── package.py                # Build Lambda deployment zips under build/lambda/
├── tests/                        # Offline pytest unit tests (indicators, collector, alerter)
├── data/                         # Local runtime data (gitignored except .gitkeep)
└── docs/                         # Specifications, plans, worklogs, evidence, reports
    ├── learner_week_plan/        # Weekly feature plans & status checklists
    ├── worklog/                  # Detailed time-tracked session logs
    ├── evidence/                 # AWS screenshots & indicator sample CSVs/charts
    └── report/                   # Weekly/final reports & cost summaries
```

### Directory Details

- **`local/`** — Local development and validation scripts:
  - `test_api.py`: Verifies the Alpha Vantage API key, response structure, and offline parsing logic.
  - `collector.py`: Fetches `TIME_SERIES_DAILY` for each configured ticker and writes Hive-partitioned JSON Lines files to `data/raw/prices/dt=YYYY-MM-DD/ticker=XXX/data.json` (`trade_date`, `open`, `high`, `low`, `close`, `volume`; `dt` and `ticker` live in the partition path). Skips existing files by default to protect free-tier quota (`--force` to overwrite), retries transient errors with backoff, and stops immediately on quota notices (`Note`/`Information`).
  - `indicators.py`: Computes `SMA20`, `SMA50`, `RSI14` (Wilder), `EMA12`, `EMA26`, `MACD`, signal, and histogram using `pandas`, exporting sample CSVs and `matplotlib` charts under `docs/evidence/indicators/` as the validation reference for AWS Glue.
  - `validate.py`: Compares Glue Parquet outputs against `local/indicators.py` across all 5 tickers and writes validation summaries.
- **`lambda/`** — Serverless compute:
  - `collector/lambda_function.py`: Ports `local/collector.py` using Python's standard library (`urllib`) and `boto3` (no external packaging required), writing daily JSON Lines partitions directly to S3 and triggering `glue:StartJobRun` when new raw files are written.
  - `alerter/lambda_function.py`: Queries Athena curated signals in workgroup `stock-lake-wg`, evaluates RSI and MACD crossover rules on the latest `trade_date`, publishes a conditional digest email via Amazon SNS (`stock-signals`), and writes per-ticker idempotency markers to `alerts/dt=<trade_date>/ticker=XXX.json`.
- **`sql/`** — Amazon Athena SQL scripts:
  - `01_create_raw_table.sql`: Creates database `stock_data_lake` and external table `raw_prices` with Hive partition projection (`dt` daily date range, `ticker` enum) over S3 raw JSON Lines.
  - `02_query_raw_samples.sql`: Row counts and date ranges per ticker/partition, sample rows, and `ROW_NUMBER()` deduplication by `(ticker, trade_date)` keeping the latest `dt`.
  - `curated_indicators.sql`: Creates external table `stock_data_lake.indicators` (Parquet) with partition projection on `ticker`.
  - `signals.sql`: Analytical queries (Q1–Q4) for indicator preview, latest RSI status, overbought/oversold days, and MACD crossovers in workgroup `stock-lake-wg`.
  - `alerts.sql`: Latest-row per-ticker query with `LAG(macd_hist)` used by `lambda/alerter/lambda_function.py`.
- **`glue/`** — AWS Glue Python Shell ETL:
  - `indicators_job.py`: Reads raw partitions, deduplicates by latest `dt`, computes technical indicators (`SMA20`, `SMA50`, `RSI14`, `EMA12/26`, `MACD`), writes Snappy Parquet to `curated/indicators/ticker=XXX/`, and renders three-panel PNG charts to `curated/charts/ticker=XXX/latest.png`.
- **`iac/`** — CloudFormation templates and packaging:
  - `foundation.yaml` and `pipeline.yaml`: Parameterized CloudFormation stacks passing the existing `LabRole` ARN (no IAM roles created) and validated with `cfn-lint`.
  - `package.py`: Packages `lambda/collector` and `lambda/alerter` into zip archives for deployment.
- **`tests/`** — Offline `pytest` unit test suite (`test_indicators.py`, `test_collector.py`, `test_collector_quota.py`, `test_alerter.py`).
- **`docs/evidence/`** — Evidence screenshots named `YYYYMMDD-service-description.png` (each showing AWS Account ID, Region, and timestamp), plus local indicator CSVs, charts, and hand calculations (`docs/evidence/indicators/hand-calc.md`).
- **`docs/learner_week_plan/`** — Weekly feature plans and checklists used to track progress.
- **`docs/report/`** — Weekly/final reports, architecture documentation, and cost summaries (explicitly noting AI-assisted parts).

---

## Documentation Index

| Topic | File |
| --- | --- |
| Project overview, decisions, current status, next actions | [CONTEXT.md](CONTEXT.md) |
| Assignment requirements and constraints | [docs/00-requirements.md](docs/00-requirements.md) |
| 4-week roadmap | [docs/01-roadmap.md](docs/01-roadmap.md) |
| Week 1 plan and status | [docs/learner_week_plan/week1-plan.md](docs/learner_week_plan/week1-plan.md) |
| Week 2 plan and status | [docs/learner_week_plan/week2-plan.md](docs/learner_week_plan/week2-plan.md) |
| Week 3 plan and status | [docs/learner_week_plan/week3-plan.md](docs/learner_week_plan/week3-plan.md) |
| Week 4 plan and status | [docs/learner_week_plan/week4-plan.md](docs/learner_week_plan/week4-plan.md) |
| System architecture | [docs/02-architecture.md](docs/02-architecture.md) |
| Data source, Terms of Service review, and API verification | [docs/03-data-source.md](docs/03-data-source.md) |
| Data design, schemas, indicator formulas, alert rules | [docs/04-data-design.md](docs/04-data-design.md) |
| Risks and cost management | [docs/05-risks-and-cost.md](docs/05-risks-and-cost.md) |
| AWS Learner Lab foundation setup | [docs/06-aws-foundation.md](docs/06-aws-foundation.md) |
| Security review | [docs/07-security-review.md](docs/07-security-review.md) |
| AI usage log | [docs/ai-usage-log.md](docs/ai-usage-log.md) |
| Detailed weekly worklogs | [docs/worklog/week-01.md](docs/worklog/week-01.md), [docs/worklog/week-02.md](docs/worklog/week-02.md), [docs/worklog/week-03.md](docs/worklog/week-03.md), [docs/worklog/week-04.md](docs/worklog/week-04.md) |

---

## Quick Start (Local Development)

### 1. Setup

```powershell
# Install dependencies (requires uv and Python 3.14+)
uv sync

# Copy environment template and add your Alpha Vantage free API key
Copy-Item .env.example .env
```

### 2. Run Local Scripts

```powershell
# Smoke test Alpha Vantage API & offline parser
uv run python local/test_api.py

# Collect daily prices into data/raw/prices/dt=YYYY-MM-DD/ticker=XXX/data.json
uv run python local/collector.py

# Compute local reference indicators (SMA20, SMA50, RSI14, MACD) and charts
uv run python local/indicators.py
```

### 3. Quality Checks

```powershell
uv run ruff check .
uv run ruff format --check .
uv run pytest -v
```

---

## AWS Learner Lab Constraints & Conventions

- **Region:** Strictly `us-east-1`.
- **IAM:** Use the pre-provisioned `LabRole` only — never create IAM users, groups, or roles.
- **Encryption:** Use SSE-S3 (`AES256`) — never KMS.
- **Networking & Cost Control:** No VPC, NAT Gateway, EC2, or RDS. Keep Lambda memory low (128–256 MB), timeout `< 60s`, reserved concurrency `1`, CloudWatch log retention `7` days, and EventBridge rules disabled outside active tests.
- **Tagging:** Tag every AWS resource with `Project=StockDataLake` and `Owner=<name>`.
- **Security:** Never commit API keys (`.env`) or downloaded market data (`data/`).
- **Documentation & Code Style:** Written in English; record all AI-assisted work in [docs/ai-usage-log.md](docs/ai-usage-log.md).
