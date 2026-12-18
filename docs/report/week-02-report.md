# Week 2 Progress Report — Stock Market Data Lake

- **Student:** Hà Duy Anh — `24110072` (Solo — all roles: design, development, deployment, testing, reporting)
- **Course:** Cloud Computing, Term 2, Semester 1, 2026–2027
- **Supervisor:** Huỳnh Xuân Phụng
- **Reporting Period:** Week 2 (2026-12-14 to 2026-12-18)
- **Repository:** [PhemieIris/stock-data-lake](https://github.com/PhemieIris/stock-data-lake)
- **AWS Environment:** AWS Academy Learner Lab (`us-east-1`, Account ID `2111-2553-3105`, `LabRole` only)
- **Total Logged Time (Week 2):** **8.50 hours** (requirement: >= 8.0 hours; detailed in `docs/worklog/week-02.md`)

> **Scope note:** This report focuses strictly on Week 2 deliverables and does not repeat Week 1 material (requirements analysis, Alpha Vantage Terms of Service review, architecture diagram, S3 foundation, `local/collector.py`, and initial CI setup).

---

## 1. Supervisor Feedback and How It Was Addressed

| Supervisor Feedback (Post–Week 1) | Action Taken in Week 2 | Evidence / Reference |
| --- | --- | --- |
| Continue the plan: complete the data pipeline and add technical indicators; commit regularly during the week. | Delivered the complete end-to-end ingestion, transformation, and query pipeline on AWS (Lambda + EventBridge -> S3 raw -> Athena raw -> Glue `stock-indicators` -> S3 curated Parquet -> Athena curated/signals) across small, feature-scoped commits throughout the week (Dec 15, Dec 17, Dec 18). | Section 2 progress table and `docs/worklog/week-02.md` |
| For every finished item, put the matching commit link in the report. | Every feature (F0–F6) in Section 2 and every worklog session in `docs/worklog/week-02.md` includes direct clickable GitHub commit links. | Section 2 table below |
| Store indicator results (sample data and charts) in the repository. | Committed 5 sample CSVs (`*-sample.csv`), 5 three-panel indicator charts (`*-indicators.png`), a manual hand-calculation verification (`hand-calc.md`), and the Glue-vs-local validation report (`validation.md`) under `docs/evidence/indicators/`. | `docs/evidence/indicators/` ([`29e6653`](https://github.com/PhemieIris/stock-data-lake/commit/29e6653), [`ce73489`](https://github.com/PhemieIris/stock-data-lake/commit/ce73489), [`6d52e00`](https://github.com/PhemieIris/stock-data-lake/commit/6d52e00)) |

---

## 2. Week 2 Progress Table (F0 to F6)

Checkpoint target (`docs/01-roadmap.md`): *data lands in S3 automatically, Glue produces correct indicators, Athena queries work.* — **Achieved.**

| # | Feature | Status | Key Deliverables & Evidence | Commit Link(s) |
| --- | --- | --- | --- | --- |
| **F0** | Local reference indicators | Done | `local/indicators.py` (SMA20, SMA50, RSI14 Wilder, EMA12/26, MACD/signal/hist); 5 sample CSVs & charts; hand-calc verification (`docs/evidence/indicators/hand-calc.md`). | [`29e6653`](https://github.com/PhemieIris/stock-data-lake/commit/29e6653), [`ce73489`](https://github.com/PhemieIris/stock-data-lake/commit/ce73489), [`ae57063`](https://github.com/PhemieIris/stock-data-lake/commit/ae57063) |
| **F1** | Lambda collector & EventBridge schedule | Done | `lambda/collector/lambda_function.py` deployed as `stock-collector` (`us-east-1`, `LabRole`, no VPC, 7-day log retention) + EventBridge rule `stock-collector-daily` (tested & left `DISABLED`). | [`c7a7662`](https://github.com/PhemieIris/stock-data-lake/commit/c7a7662), [`e91e74c`](https://github.com/PhemieIris/stock-data-lake/commit/e91e74c), [`9f85155`](https://github.com/PhemieIris/stock-data-lake/commit/9f85155) |
| **F2** | Historical backfill | Done | `outputsize=compact` backfill (~100 sessions per ticker for AAPL, MSFT, GOOGL, AMZN, TSLA) in S3; `outputsize=full` tested and logged in `docs/04-data-source.md`. | [`ebd2a3a`](https://github.com/PhemieIris/stock-data-lake/commit/ebd2a3a), [`2a88e1d`](https://github.com/PhemieIris/stock-data-lake/commit/2a88e1d) |
| **F3** | Glue Data Catalog & Athena on raw data | Done | `sql/01_create_raw_table.sql`, `sql/02_query_raw_samples.sql`; `stock_data_lake.raw_prices` external table with partition projection; row-count, sample, and deduplication screenshots. | [`8494435`](https://github.com/PhemieIris/stock-data-lake/commit/8494435), [`dcb463b`](https://github.com/PhemieIris/stock-data-lake/commit/dcb463b) |
| **F4** | Glue job for indicators (`stock-indicators`) | Done | `glue/indicators_job.py` deployed as AWS Glue Python Shell job `stock-indicators` (`us-east-1`, `LabRole`); outputs Snappy Parquet to `curated/indicators/ticker=XXX/part-0000.parquet`. | [`e2b373e`](https://github.com/PhemieIris/stock-data-lake/commit/e2b373e), [`835c02c`](https://github.com/PhemieIris/stock-data-lake/commit/835c02c) |
| **F5** | Validation & Athena on indicators | Done | `local/validate.py`, `docs/evidence/indicators/validation.md` (**PASS**, max abs diff <= `5.00e-07`), `sql/curated_indicators.sql`, `sql/signals.sql`, Athena signal query screenshot. | [`6d52e00`](https://github.com/PhemieIris/stock-data-lake/commit/6d52e00) |
| **F6** | Engineering housekeeping | Done | Ruff lint errors reduced **65 -> 0**; offline unit tests added (`tests/test_indicators.py`, 4 passed); docs, AI usage log, cost log (`$0 of $50`), and clean audit screenshots updated. | [`3fd175e`](https://github.com/PhemieIris/stock-data-lake/commit/3fd175e), [`e3ea28a`](https://github.com/PhemieIris/stock-data-lake/commit/e3ea28a) |

---

## 3. Implementation Results and Evidence

### 3.1 Lambda Collector and EventBridge Schedule (F1)

- **Function:** `stock-collector` (`lambda/collector/lambda_function.py`), implemented using Python standard library `urllib` + `boto3` (zero external deployment package dependencies).
- **Compliance:** Deployed in `us-east-1` with `LabRole`, no VPC, API key passed via masked environment variable (never committed), CloudWatch log group `/aws/lambda/stock-collector` retention set to **7 days**, and resources tagged with `Project=StockDataLake`.
- **Schedule:** EventBridge rule `stock-collector-daily` configured with a post-market-close cron schedule, enabled to verify an automated run, then returned to `DISABLED` to protect free-tier quota and Learner Lab budget.
- **Evidence screenshots:**
  - `docs/evidence/20261217-lambda-env-masked.png` (environment configuration)
  - `docs/evidence/20261217-cloudwatch-retention.png` (7-day log retention)
  - `docs/evidence/20261217-lambda-manual-run.png` (manual invocation)
  - `docs/evidence/20261217-eventbridge-rule.png` (EventBridge rule)
  - `docs/evidence/20261217-lambda-scheduled-run.png` (automated scheduled run)
  - `docs/evidence/20261217-lambda-edgecase-log.png` (edge-case / idempotent skip handling)
  - `docs/evidence/20261217-lab-audit-clean.png` (clean end-of-session audit)

### 3.2 Real S3 Partition Layout and Backfill Outcome (F2)

Data lands in bucket `stock-lake-haduyanh-001` (`us-east-1`, SSE-S3 `AES256`, Block Public Access enabled) using Hive-style partitioning:

```text
s3://stock-lake-haduyanh-001/
├── raw/prices/dt=YYYY-MM-DD/ticker={AAPL,AMZN,GOOGL,MSFT,TSLA}/data.json   (JSON Lines)
└── curated/indicators/ticker={AAPL,AMZN,GOOGL,MSFT,TSLA}/part-0000.parquet  (Snappy Parquet)
```

- **Backfill outcome:** All 5 tickers (`AAPL`, `MSFT`, `GOOGL`, `AMZN`, `TSLA`) were backfilled with `outputsize=compact`, yielding **100 trading sessions per ticker** (500 curated rows total), exceeding the >= 50-session minimum required for `SMA50` and `MACD(12, 26, 9)`.
- **Evidence screenshots:** `docs/evidence/20261217-s3-backfill-partitions.png`, `docs/evidence/20261217-s3-backfill-rowcount.png`, `docs/evidence/20261217-alphavantage-outputsize-full.png`.

### 3.3 Athena Queries on Raw and Curated Tables (F3 & F5)

- **Raw table (`stock_data_lake.raw_prices`):** Created via `sql/01_create_raw_table.sql` using Athena partition projection (`dt` date range + `ticker` enum) to avoid Glue Crawler minimum billing. Verified with `sql/02_query_raw_samples.sql` (per-ticker row counts, sample rows, and latest-`dt` deduplication).
  - Evidence: `docs/evidence/20261217-athena-raw-rowcount.png`, `docs/evidence/20261217-athena-raw-sample.png`, `docs/evidence/20261217-athena-raw-dedup.png`.
- **Curated table (`stock_data_lake.indicators`):** Created via `sql/curated_indicators.sql` over Snappy Parquet files with `ticker` partition projection.
- **Signal queries (`sql/signals.sql`):** Executed preview (Q1), latest RSI status per ticker (Q2), RSI > 70 / < 30 alerts (Q3), and MACD signal-line crossings (Q4). On Q4 (`docs/evidence/20261218-athena-indicators-query.png`), Athena v3 returned **36 MACD crossover signals** across the 5 tickers in **610 ms**, scanning only **19.62 KB**.

### 3.4 AWS Glue Job (`stock-indicators`) and Glue vs Local Validation (F4 & F5)

- **Glue job:** Deployed `glue/indicators_job.py` as AWS Glue Python Shell job **`stock-indicators`** (`us-east-1`, `LabRole`, smallest capacity `0.0625 DPU`, on-demand only, `/aws-glue/python-jobs/output` retention set to 7 days).
  - Evidence: `docs/evidence/20261218-glue-job-config.png`, `docs/evidence/20261218-glue-job-run.png`, `docs/evidence/20261218-s3-curated-parquet.png`.
- **Validation (`local/validate.py` -> `docs/evidence/indicators/validation.md`):** Compared the Glue curated Parquet files against the local reference output from `local/indicators.py` across all 9 numeric columns (`close`, `sma_20`, `sma_50`, `rsi_14`, `ema_12`, `ema_26`, `macd`, `macd_signal`, `macd_hist`) with tolerance `1e-06`:

| Ticker | Glue Rows | Local Rows | One-Side Only | Null Mismatches | Max Abs Diff | Worst Column | Result |
| --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| AAPL | 100 | 100 | 0 | 0 | `5.00e-07` | `rsi_14` | **PASS** |
| AMZN | 100 | 100 | 0 | 0 | `5.00e-07` | `rsi_14` | **PASS** |
| GOOGL | 100 | 100 | 0 | 0 | `4.98e-07` | `macd_signal` | **PASS** |
| MSFT | 100 | 100 | 0 | 0 | `4.97e-07` | `rsi_14` | **PASS** |
| TSLA | 100 | 100 | 0 | 0 | `5.00e-07` | `ema_12` | **PASS** |

All differences (`<= 5.00e-07`) are strictly due to the 6-decimal rounding in the local reference CSV.

### 3.5 Indicator Sample Data and Charts in the Repository (F0)

All sample CSVs, charts (three panels: Price + SMA20/SMA50, RSI14 with 30/70 thresholds, MACD + Signal + Histogram), and hand-calculation notes are stored under `docs/evidence/indicators/`:

| Ticker | Sample CSV | Chart (PNG) |
| --- | --- | --- |
| AAPL | `docs/evidence/indicators/AAPL-sample.csv` | `docs/evidence/indicators/AAPL-indicators.png` |
| AMZN | `docs/evidence/indicators/AMZN-sample.csv` | `docs/evidence/indicators/AMZN-indicators.png` |
| GOOGL | `docs/evidence/indicators/GOOGL-sample.csv` | `docs/evidence/indicators/GOOGL-indicators.png` |
| MSFT | `docs/evidence/indicators/MSFT-sample.csv` | `docs/evidence/indicators/MSFT-indicators.png` |
| TSLA | `docs/evidence/indicators/TSLA-sample.csv` | `docs/evidence/indicators/TSLA-indicators.png` |

Additional verification artifacts: `docs/evidence/indicators/hand-calc.md` (manual AAPL RSI14 Wilder & EMA12 verification) and `docs/evidence/indicators/validation.md` (Glue vs local comparison).

---

## 4. Technical Findings

1. **`outputsize=full` is premium-only on Alpha Vantage:** Testing `local/collector.py --tickers AAPL --outputsize full --force` on 2026-12-17 returned HTTP 200 with an `Information` payload stating that `outputsize=full` is a premium feature for `TIME_SERIES_DAILY` (`docs/evidence/20261217-alphavantage-outputsize-full.png`). The pipeline therefore uses `outputsize=compact` (~100 trading days), which is sufficient for all required indicators (`SMA50`, `RSI14`, `MACD`).
2. **Observed daily request limit & quota preservation:** Alpha Vantage's free tier allows ~25 requests/day. On 2026-12-17, 5 requests were used for the 5-ticker backfill and 1 request for the `outputsize=full` check; subsequent re-runs consumed **0 requests** because of idempotent skip-if-exists logic in the collector. Both `Note` and `Information` responses are detected explicitly in `lambda/collector/lambda_function.py`.
3. **Deduplication across `dt=` partitions:** Because each daily `outputsize=compact` run writes a `dt=YYYY-MM-DD` snapshot containing ~100 overlapping `trade_date` rows, both Athena raw queries (`sql/02_query_raw_samples.sql` using `row_number() OVER (PARTITION BY ticker, trade_date ORDER BY dt DESC)`) and the Glue job (`glue/indicators_job.py` sorting by `["ticker", "trade_date", "dt"]` and keeping `last`) deterministically deduplicate to one row per `(ticker, trade_date)` using the latest `dt` partition.
4. **Partition projection over Glue Crawler:** Using Athena `TBLPROPERTIES` partition projection eliminated the 10-minute minimum Glue Crawler billing and made new `dt=` / `ticker=` partitions immediately queryable without `MSCK REPAIR TABLE`.

---

## 5. Problems and Solutions

| Problem | Root Cause | Solution |
| --- | --- | --- |
| Alpha Vantage `outputsize=full` blocked | Free tier restricts `outputsize=full` to premium plans and returns HTTP 200 with an `Information` field. | Verified and documented in `docs/04-data-source.md`; standardized on `outputsize=compact` (~100 sessions) and added body inspection for `Note`/`Information` fields. |
| Duplicate `trade_date` rows across daily S3 snapshots | Each daily `compact` fetch returns ~100 overlapping historical trading days into a new `dt=` partition. | Implemented deterministic deduplication by `(ticker, trade_date)` keeping the latest `dt` in both `sql/02_query_raw_samples.sql` and `glue/indicators_job.py`, verified by offline unit test (`test_deduplicate_keeps_latest_dt`). |
| Ruff baseline lint errors & `pytest` picking up CLI script | 65 baseline Ruff errors carried over from Week 1; `uv run pytest -v` fell back to discovering `local/test_api.py` (a CLI script) because `tests/` did not exist yet. | Resolved all Ruff lint/format issues (**65 -> 0 errors**) and added offline unit tests in `tests/test_indicators.py` (4/4 passed) so both `ruff` and `pytest` quality gates pass cleanly. |
| Ensuring Glue job math matches local reference | Floating-point or window-seeding discrepancies (especially Wilder RSI and EMA `adjust=False`) can cause silent indicator drift. | Mirrored the exact `local/indicators.py` calculation logic in `glue/indicators_job.py` and verified all 5 tickers with `local/validate.py` (`PASS`, max abs diff <= `5.00e-07`). |

---

## 6. Cost for the Week

- **Recorded spend:** **`$0 of $50` used** as of 2026-12-18 (`docs/evidence/20261218-lab-budget-end.png`).
- **End-of-session audit (`docs/evidence/20261218-lab-audit-clean.png`):** Verified in `us-east-1` (Account `2111-2553-3105`) at `2026-12-18 14:09:25 UTC`:
  - Only expected `Project=StockDataLake` resources exist: S3 bucket `stock-lake-haduyanh-001`, Lambda `stock-collector`, EventBridge rule `stock-collector-daily` (**`DISABLED`**), and Glue job `stock-indicators` (on-demand only).
  - Zero EC2 instances, NAT Gateways, Elastic IPs, EBS volumes, or Glue Crawlers.
  - Both CloudWatch log groups (`/aws/lambda/stock-collector` and `/aws-glue/python-jobs/output`) enforce **7-day** retention.
- `docs/06-risks-and-cost.md` has been updated with the Week 2 per-service cost breakdown and saving controls.

---

## 7. Week 1 Carry-Over Resolved

1. **`local/indicators.py`:** Implemented in F0 ([`29e6653`](https://github.com/PhemieIris/stock-data-lake/commit/29e6653)), verified by hand calculation ([`ce73489`](https://github.com/PhemieIris/stock-data-lake/commit/ce73489)), and used as the reference oracle to validate the AWS Glue job ([`6d52e00`](https://github.com/PhemieIris/stock-data-lake/commit/6d52e00)).
2. **65 baseline Ruff errors:** Reduced from **65 errors -> 0 errors** (`uv run ruff check .` and `uv run ruff format --check .` both pass across all 11 Python files; offline `uv run pytest -v` passes 4/4 tests in [`e3ea28a`](https://github.com/PhemieIris/stock-data-lake/commit/e3ea28a)).
3. **`docs/04-data-source.md` verification items:** Both `outputsize=full` result and observed daily request limit are now tested and documented ([`8494435`](https://github.com/PhemieIris/stock-data-lake/commit/8494435)).
4. **Week 1 documentation/evidence fixes:** Duplicate `.png.png` filenames renamed, duplicated `evidence/evidence/` path fixed, stray `[wait]` removed from `docs/01-roadmap.md`, `docs/worklog/week-01.md` hours reconciled (`8.8h`) with commit hashes, and `docs/learner_week_plan/week1-plan.md` updated.

---

## 8. AI-Assisted Parts

All AI-assisted work in Week 1 and Week 2 is logged with reviewer actions in `docs/ai-usage-log.md` (empty Week 1 "What I did" rows were also completed in [`e3ea28a`](https://github.com/PhemieIris/stock-data-lake/commit/e3ea28a)):

- **Claude:** Assisted in drafting `local/indicators.py`, `lambda/collector/lambda_function.py`, `glue/indicators_job.py`, `local/validate.py`, Athena DDL/signal SQL (`sql/*.sql`), and the Week 2 plan/worklog structure. I verified the indicator math by hand (`hand-calc.md`), adjusted code to match S3 partition layout and Ruff/Learner Lab rules, deployed and executed every component on AWS, and validated Glue output against the local reference.
- **Gemini:** Assisted with AWS Learner Lab deployment troubleshooting (Lambda/EventBridge/CloudWatch), engineering housekeeping (F6), offline unit tests (`tests/test_indicators.py`), and drafting this Week 2 report. I reviewed all changes, ran all quality gates (`ruff`, `pytest`, pre-commit hooks), and verified every commit hash and screenshot against my AWS account.

---

## 9. Week 3 Plan

1. **SNS & Lambda Alerter:** Create an SNS topic with email subscription and implement a Lambda alerter triggered after curated data updates to send notifications on RSI (> 70 / < 30) and MACD signal-line crossovers.
2. **Athena Workgroup:** Configure a dedicated Athena workgroup with per-query data-scan limits and query-result location under `s3://stock-lake-haduyanh-001/athena-results/`.
3. **Automated Charts to S3:** Extend the pipeline to render updated indicator charts (PNG) and store them in the curated/charts S3 prefix.
4. **CloudWatch Alarms & Monitoring:** Add CloudWatch alarms for Lambda errors/throttles and Glue job failures while keeping 7-day log retention.
5. **Security & Compliance Review:** Re-verify private S3 bucket policies, SSE-S3 encryption, `LabRole`-only permissions, and secret hygiene.
6. **Infrastructure as Code (IaC):** Package core resources (S3, Lambda, EventBridge, Glue, SNS) into CloudFormation templates under `iac/`, validated with `cfn-lint` in CI.
