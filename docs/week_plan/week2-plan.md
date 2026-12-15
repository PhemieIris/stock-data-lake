# Week 2 Plan (2026-12-14 to 2026-12-18)

Report due: 2026-12-18. The plan is organised by feature, not by day.

Checkpoint (from docs/01-roadmap.md): data lands in S3 automatically, Glue produces correct indicators, Athena queries work.

## Supervisor feedback after week 1

- Continue the plan: complete the data pipeline and add technical indicators; commit regularly during the week.
- For every finished item, put the matching commit link in the report.
- Store indicator results (sample data and charts) in the repository.

## Carry-over from week 1

- local/indicators.py was not done.
- Two verification items in docs/04-data-source.md are still empty: `outputsize=full` result and observed daily request limit.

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
- Fix documentation inconsistencies (list below).
- Fill the "What I did" column in docs/ai-usage-log.md for the empty rows.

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

# Remove after finish

Checklist bằng chứng tuần 2
☐ Tính năng Bằng chứng cần có Loại Gợi ý tên / vị trí
x F0 Commit local/indicators.py (ghi hash) Commit worklog
x F0 CSV mẫu SMA/RSI/MACD của ít nhất 1 mã (vài dòng) File repo docs/evidence/indicators/AAPL-sample.csv
x F0 Đồ thị giá + SMA, RSI, MACD File repo docs/evidence/indicators/AAPL-_.png
x F0 Bản tính tay RSI/MACD khớp với code Ghi chú/ảnh docs/evidence/indicators/hand-calc.md
☐ F1 Trang cấu hình Lambda: runtime, RAM, timeout, không gắn VPC, role LabRole, tag Ảnh AWS -lambda-config.png
☐ F1 Biến môi trường (che API key) Ảnh AWS -lambda-env-masked.png
☐ F1 Lần chạy thủ công thành công + log CloudWatch Ảnh AWS -lambda-manual-run.png
☐ F1 EventBridge rule: cron + trạng thái (DISABLED / ENABLED lúc test) Ảnh AWS -eventbridge-rule.png
☐ F1 Lần chạy theo lịch thật sự ghi được vào S3 Ảnh AWS -lambda-scheduled-run.png
☐ F1 Log case rỗng (cuối tuần) hoặc dính quota (Note/Information) Ảnh AWS -lambda-edgecase-log.png
☐ F1 Log group có retention 7 ngày Ảnh AWS -cloudwatch-retention.png
☐ F1 Commit Lambda + cấu hình Commit worklog
☐ F2 S3 liệt kê partition dt=/ticker= của cả 5 mã Ảnh AWS -s3-backfill-partitions.png
☐ F2 Kết quả thử outputsize=full (ghi vào 04-data-source.md) Ảnh + ghi chú -alphavantage-full-test.png
☐ F2 Giới hạn request/ngày quan sát được (ghi vào 04-data-source.md) Ghi chú docs/04
☐ F3 Bảng raw trong Catalog/Athena (DDL hoặc crawler) Ảnh AWS -athena-raw-table.png
☐ F3 Query mẫu trên bảng raw có kết quả Ảnh AWS -athena-raw-query.png
☐ F3 Cách khử trùng (ticker, trade_date) giữa các dt Ghi chú + commit báo cáo
☐ F4 Cấu hình Glue job: Python Shell, cỡ nhỏ nhất, role LabRole, tag Ảnh AWS -glue-job-config.png
☐ F4 Job run Succeeded + thời gian chạy Ảnh AWS -glue-job-run.png
☐ F4 S3 curated/indicators/ticker=.../_.parquet Ảnh AWS -s3-curated-parquet.png
☐ F4 Commit script Glue Commit worklog
☐ F5 Kết quả đối chiếu Glue vs local (chênh lệch chỉ do làm tròn) File repo docs/evidence/indicators/validation.md
☐ F5 Bảng curated + query tín hiệu (RSI > 70/< 30, MACD cắt signal) Ảnh AWS -athena-indicators-query.png
☐ F6 Số lỗi Ruff trước/sau (65 → ?) Ghi chú + commit worklog
☐ F6 ai-usage-log.md đã điền cột "What I did" File repo docs
