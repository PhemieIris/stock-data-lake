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
                    └─▶ S3 Curated Zone: curated/indicators/ticker=XXX/*.parquet
                          └─▶ Amazon Athena (Signal Queries) ──▶ Lambda Alerter & SNS (planned)
```

- **Architecture specification:** [docs/03-architecture.md](docs/03-architecture.md)
- **Architecture diagram:** [docs/evidence/20261210-architecture-diagrams.webp](docs/evidence/20261210-architecture-diagrams.webp)
- **Data design & formulas:** [docs/05-data-design.md](docs/05-data-design.md)

---

## Current Progress

| Scope | Feature | Status | Key Artifacts |
| --- | --- | --- | --- |
| Week 1 | Requirements, roadmap, architecture, ToS review, S3 foundation, local collector, CI/Ruff | Done | [docs/learner_week_plan/week1-plan.md](docs/learner_week_plan/week1-plan.md), [docs/worklog/week-01.md](docs/worklog/week-01.md) |
| Week 2 (F0) | Local reference indicators (`SMA20`, `SMA50`, `RSI14`, `MACD`) + hand calculation | Done | `local/indicators.py`, `docs/evidence/indicators/` |
| Week 2 (F1) | AWS Lambda collector & EventBridge schedule | Done | `lambda/collector/lambda_function.py`, `docs/evidence/20261217-lambda-*.png` |
| Week 2 (F2) | Historical backfill (`outputsize=compact`) & `outputsize=full` check | Done | `docs/04-data-source.md`, `docs/evidence/20261217-s3-backfill-*.png` |
| Week 2 (F3) | Athena raw database & external table (partition projection + dedup queries) | Done | `sql/01_create_raw_table.sql`, `sql/02_query_raw_samples.sql` |
| Week 2 (F4–F6) | Glue indicator ETL, validation vs local reference, housekeeping | In progress | [docs/learner_week_plan/week2-plan.md](docs/learner_week_plan/week2-plan.md) |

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
│   └── indicators.py             # Pandas SMA/RSI/MACD reference & chart generator
├── lambda/                       # AWS Lambda functions
│   └── collector/
│       └── lambda_function.py    # EventBridge -> Alpha Vantage -> S3 raw collector
├── sql/                          # Amazon Athena DDL & analytical queries
│   ├── 01_create_raw_table.sql   # stock_data_lake.raw_prices (partition projection)
│   └── 02_query_raw_samples.sql  # Row counts, sample rows, and latest-dt deduplication
├── glue/                         # AWS Glue Python Shell ETL job (planned: F4)
├── iac/                          # Infrastructure as Code templates (planned: Week 3)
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
- **`lambda/`** — Serverless compute:
  - `collector/lambda_function.py`: Ports `local/collector.py` using Python's standard library (`urllib`) and `boto3` (no external packaging required), writing daily JSON Lines partitions directly to S3.
  - *(Planned)* `alerter`: Queries Athena curated signals and publishes conditional alerts via Amazon SNS.
- **`sql/`** — Amazon Athena SQL scripts:
  - `01_create_raw_table.sql`: Creates database `stock_data_lake` and external table `raw_prices` with Hive partition projection (`dt` daily date range, `ticker` enum) over S3 raw JSON Lines.
  - `02_query_raw_samples.sql`: Row counts and date ranges per ticker/partition, sample rows, and `ROW_NUMBER()` deduplication by `(ticker, trade_date)` keeping the latest `dt`.
- **`glue/`** — *(Planned)* AWS Glue Python Shell job to read raw partitions, deduplicate, compute technical indicators, and write Parquet to `curated/indicators/ticker=XXX/`.
- **`iac/`** — *(Planned)* CloudFormation or Terraform templates passing the existing `LabRole` ARN as a parameter (no IAM roles created).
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
| System architecture | [docs/03-architecture.md](docs/03-architecture.md) |
| Data source, Terms of Service review, and API verification | [docs/04-data-source.md](docs/04-data-source.md) |
| Data design, schemas, indicator formulas, alert rules | [docs/05-data-design.md](docs/05-data-design.md) |
| Risks and cost management | [docs/06-risks-and-cost.md](docs/06-risks-and-cost.md) |
| AWS Learner Lab foundation setup | [docs/07-aws-foundation.md](docs/07-aws-foundation.md) |
| AI usage log | [docs/ai-usage-log.md](docs/ai-usage-log.md) |
| Detailed weekly worklogs | [docs/worklog/week-01.md](docs/worklog/week-01.md), [docs/worklog/week-02.md](docs/worklog/week-02.md) |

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
