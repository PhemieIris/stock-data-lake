# Week 4 Progress Report — Stock Market Data Lake

- **Student:** Hà Duy Anh — `24110072` (Solo — all roles: design, development, deployment, testing, reporting)
- **Course:** Cloud Computing, Term 2, Semester 1, 2026–2027
- **Supervisor:** Huỳnh Xuân Phụng
- **Reporting Period:** Week 4 (2026-12-28 to 2027-01-01)
- **Repository:** [PhemieIris/stock-data-lake](https://github.com/PhemieIris/stock-data-lake) (branch: `master`)
- **AWS Environment:** AWS Academy Learner Lab (`us-east-1`, Account ID `2111-2553-3105`, `LabRole` only)
- **Total Logged Time (Week 4):** **8.0 hours** (requirement: >= 8.0 hours; detailed in `docs/worklog/week-04.md`)
- **Final Report:** `docs/report/Stock-Market-Data-Lake-Final-Report.docx`

---

## 1. Work Completed

- **Fixed `stock-alerter` idempotency:** switched from a single daily marker to per-ticker, per-`trade_date` markers (`alerts/dt=<trade_date>/ticker=XXX.json`) with offline unit tests (`tests/test_alerter.py`) to avoid both duplicate emails and missed alerts when a ticker's upstream data is delayed; verified live on `as_of=2026-10-20` (`sent` -> `skipped`). Commit: [`4cb06fc`](https://github.com/PhemieIris/stock-data-lake/commit/4cb06fc).
- **Redacted API key in collector error logs and added quota tests:** masked the API key in `QuotaError` / `AlphaVantageError` messages in `lambda/collector/lambda_function.py` and added offline unit tests for Alpha Vantage `Note` and `Information` responses (`tests/test_collector_quota.py`; `20 passed`). Commit: [`01b72fb`](https://github.com/PhemieIris/stock-data-lake/commit/01b72fb).
- **Ran failure-case and idempotency tests (H2):**
  - Glue job failure with a non-existent input prefix (`s3://stock-lake-haduyanh-001/raw/does-not-exist/`): ended `FAILED` (`FileNotFoundError`) and delivered an SNS alert from `stock-ops-alarms` (`20261229-sns-glue-failed-email.png`).
  - Same-day collector re-run (`dt=2026-12-30`): all 5 tickers logged `skipped (file exists)` and `glue: skipped_no_new_data` (`20261231-collector-same-day-rerun.png`).
  - Duplicate alert prevention: verified live (`20261229-alerter-idempotency.png`) and via unit tests (`tests/test_alerter.py`).
  - Commits: [`01b72fb`](https://github.com/PhemieIris/stock-data-lake/commit/01b72fb), [`ce26d00`](https://github.com/PhemieIris/stock-data-lake/commit/ce26d00), [`041094e`](https://github.com/PhemieIris/stock-data-lake/commit/041094e).
- **Fixed EventBridge-to-Lambda permissions, refreshed docs/IaC alignment, and verified tags & retention (H3):** switched `stock-collector-daily` and `stock-glue-succeeded` targets from invoking via `LabRole` to Lambda resource-based permissions (`events.amazonaws.com` scoped to rule ARN, matching `iac/pipeline.yaml`); verified `Project=StockDataLake` / `Owner=HaDuyAnh` tags and 7-day CloudWatch log retention (`20261230-tags-log-retention.png`); refreshed stale documentation and renumbered `docs/00..07`. Commits: [`b085433`](https://github.com/PhemieIris/stock-data-lake/commit/b085433), [`f8825a8`](https://github.com/PhemieIris/stock-data-lake/commit/f8825a8).
- **Final report and demo video (H4, H5):** drafted and polished `docs/report/Stock-Market-Data-Lake-Final-Report.docx` and recorded the demo video (3 takes). Also closed Week 3 repository feedback items (H0: post-Week 3 budget screenshot and finalized `week-03-report.md` / `.docx` with all commit links). Commits: [`ffb0eab`](https://github.com/PhemieIris/stock-data-lake/commit/ffb0eab), [`68c8025`](https://github.com/PhemieIris/stock-data-lake/commit/68c8025).

---

## 2. Scheduled End-to-End Results (UTC)

Full run log: `docs/evidence/week4-e2e.md`.

- **2026-12-29 23:00 UTC — FAIL:** `stock-collector-daily` fired (`TriggeredRules = 1`, `FailedInvocations = 1`), Lambda was not invoked and wrote no log. Root cause: rule target invoked Lambda via `LabRole` with no resource-based policy. Fixed by adding `events.amazonaws.com` Lambda resource-based permission scoped to the rule ARN and removing `RoleArn` from both `stock-collector-daily` and `stock-glue-succeeded` targets.
- **2026-12-30 23:00 UTC — FAIL:** Lambda recorded 1 error with no invocation metric and no log entry; `stock-collector-errors` sent an SNS alarm email (`23:01 UTC`). CloudTrail (`20261231-cloudtrail-kms-deny.png`) showed `stock-collector` (`LabRole`) was explicitly denied `kms:Decrypt` at `23:00:06 UTC` by an organisation Service Control Policy (SCP) while the lab session was inactive, preventing Lambda from decrypting environment variables before code ran. A manual invocation at `23:13 UTC` (active session) succeeded end-to-end (`41s` Glue run, 5 tickers checked, 0 signals) and returned the alarm to `OK`.
- **2026-12-31 23:00 UTC (`2027-01-01 06:00 VN`) — PASS:** With the Learner Lab session active (started at `05:50 VN`), the scheduled run succeeded end-to-end (`docs/evidence/20270101-scheduled-e2e-run.png`): `stock-collector` wrote 5/5 tickers to `dt=2026-12-31`, `stock-indicators` finished `SUCCEEDED` in `38s`, and `stock-alerter` checked 5 tickers with `0` signals. Note: `AAPL`, `MSFT`, `GOOGL`, and `AMZN` had data through `2026-12-31`, while `TSLA` only had data through `2026-12-30` due to upstream source lag (not re-run).

---

## 3. Cost and Resource Cleanup

- **Recorded spend:** **`$0.1 of $50` used** across Weeks 1–4.
- **Budget evidence:** `docs/evidence/20261231-lab-budget-start.png` (`2026-12-31 ~06:00 VN`) and `docs/evidence/20270101-lab-budget-end.png` (`2027-01-01 06:17 VN`). Previous readings: `$0` (`2026-12-18`, `2026-12-29`). The Learner Lab budget panel does not show a per-service breakdown and may lag.
- **Post-submission cleanup audit (`2027-01-01 07:41:09 UTC`):** All project resources in `us-east-1` (EventBridge rules, Lambda functions `stock-collector`/`stock-alerter`, Glue job `stock-indicators`, SNS topics `stock-signals`/`stock-ops-alarms`, CloudWatch alarms, project log groups, Athena workgroup `stock-lake-wg`, and S3 bucket `stock-lake-haduyanh-001`) were deleted in dependency order. CloudShell audit (`docs/evidence/20270101-cleanup-audit.png`, Account `2111-2553-3105`) confirms `aws glue get-jobs`, `aws cloudwatch describe-alarms`, and `aws s3 ls` are empty, and only default Learner Lab system resources remain.

---

## 4. Known Limitations

- **Scheduled execution requires an active Learner Lab session:** unattended runs while the lab session is stopped fail with an organisation SCP explicit deny on `kms:Decrypt` before Lambda code executes, so unattended scheduling outside active sessions could not be demonstrated in this environment.
- **Monitoring gap on failed rule invocations:** `stock-collector-errors` monitors Lambda `Errors`, so it cannot detect a run where EventBridge fails to invoke Lambda (`FailedInvocations`); adding a CloudWatch alarm on the EventBridge rule's `FailedInvocations` metric would cover this case.

---

## 5. AI-Assisted Parts

All AI-assisted work is logged in `docs/ai-usage-log.md`. Claude was used to draft the demo video outline (H5). Antigravity was used to verify collector quota tests (`tests/test_collector_quota.py`), rename evidence screenshots, update and polish `docs/report/Stock-Market-Data-Lake-Final-Report.docx` from verified repository evidence, and maintain `docs/worklog/week-04.md` and `docs/ai-usage-log.md`. All AWS changes, tests, and code were reviewed and verified by the student.
