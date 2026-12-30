# Week 3 Progress Report — Stock Market Data Lake

- **Student:** Hà Duy Anh — `24110072` (Solo — all roles: design, development, deployment, testing, reporting)
- **Course:** Cloud Computing, Term 2, Semester 1, 2026–2027
- **Supervisor:** Huỳnh Xuân Phụng
- **Reporting Period:** Week 3 (2026-12-21 to 2026-12-25)
- **Repository:** [PhemieIris/stock-data-lake](https://github.com/PhemieIris/stock-data-lake) (branch: `master`)
- **AWS Environment:** AWS Academy Learner Lab (`us-east-1`, Account ID `2111-2553-3105`, `LabRole` only)
- **Total Logged Time (Week 3):** **10.30 hours** (requirement: >= 8.0 hours; detailed in `docs/worklog/week-03.md`)

> **Scope note:** This report covers Week 3 deliverables only (G0 to G7). Week 1 and Week 2 material (requirements, collector, Glue indicators job, validation, Athena raw and curated tables) is not repeated.

---

## 1. Supervisor Feedback and How It Was Addressed

| Supervisor Feedback (Post-Week 2) | Action Taken in Week 3 | Evidence / Reference |
| --- | --- | --- |
| Add SNS: topic, email subscription and a Lambda alerter for RSI > 70 / < 30 and MACD crossover; the project requires 6 services and only 5 were in place. | Created SNS topic `stock-signals` with a confirmed email subscription and implemented Lambda `stock-alerter`. The pipeline now uses S3, Lambda, EventBridge, Glue, Athena and SNS (with CloudWatch for monitoring). A real alert email was received and stored in S3. | Section 3.1 and 3.2; G1, G2 |
| The worklog says branch `main` but the repository uses `master`. | Replaced `main` with `master` in all worklogs and `TEMPLATE.md`, and changed the CI branch triggers to `master`. | G0 ([`03f8ed9`](https://github.com/PhemieIris/stock-data-lake/commit/03f8ed9), [`9d8f9dd`](https://github.com/PhemieIris/stock-data-lake/commit/9d8f9dd)) |
| Continue the plan: dedicated Athena workgroup, CloudWatch alarms, CloudFormation in `iac/` with cfn-lint. | Delivered workgroup `stock-lake-wg`, CloudWatch alarms and a failure rule, two CloudFormation templates validated by `cfn-lint` locally and in CI, and a clean test deploy and delete. | G3, G5, G7 |
| The report keeps a commit link for every finished item. | Every feature in Section 2 and every worklog session carries its commit link. | Section 2 table |

---

## 2. Week 3 Progress Table (G0 to G7)

Checkpoint target (`docs/01-roadmap.md`): *fully automatic end-to-end run and a real alert email.* — **Achieved:** one `stock-collector` trigger ran the whole chain without further action, and a real alert email was delivered and persisted (see Section 3.2).

| # | Feature | Status | Key Deliverables & Evidence | Commit Link(s) |
| --- | --- | --- | --- | --- |
| **G0** | Housekeeping | Done | Branch wording fixed (`master`) in worklogs and template; CI triggers set to `master`; plan paths aligned to `docs/learner_week_plan/`; Week 3 plan and worklog created. | [`03f8ed9`](https://github.com/PhemieIris/stock-data-lake/commit/03f8ed9), [`9d8f9dd`](https://github.com/PhemieIris/stock-data-lake/commit/9d8f9dd) |
| **G1** | SNS topic and email subscription | Done | Topic `stock-signals` with tags `Project` and `Owner`; confirmed email subscription; manual test message delivered. Evidence: `20261222-sns-topic-tags.png`, `20261222-sns-subscription-confirmed.png`, `20261222-sns-test-email.png`. | [`03f8ed9`](https://github.com/PhemieIris/stock-data-lake/commit/03f8ed9), [`9d8f9dd`](https://github.com/PhemieIris/stock-data-lake/commit/9d8f9dd) |
| **G2** | Lambda alerter | Done | `lambda/alerter/lambda_function.py`, `sql/alerts.sql`, `tests/test_alerter.py` (12 tests at this stage); function `stock-alerter` deployed; live replay of `2026-10-20` sent an SNS digest and wrote `alerts/dt=2026-10-20/signals.json`. Evidence: `20261222-lambda-alerter-config.png`, `20261224-lambda-alerter-run.png`, `20261224-alert-email.png`, `20261224-s3-alerts-partition.png`. | [`036bee0`](https://github.com/PhemieIris/stock-data-lake/commit/036bee0), [`3f31fa9`](https://github.com/PhemieIris/stock-data-lake/commit/3f31fa9) |
| **G3** | Athena workgroup | Done | Workgroup `stock-lake-wg` (engine v3, `SSE_S3` output to `athena-results/`, enforced configuration, 10 MB per-query scan limit); Q1 to Q4 and the alerter query re-run inside it. Evidence: `20261224-athena-workgroup-config.png`, `20261224-athena-workgroup-query-(1).png`, `20261224-athena-workgroup-query-(2).png`. | [`730965d`](https://github.com/PhemieIris/stock-data-lake/commit/730965d) |
| **G4** | End-to-end pipeline wiring | Done | Collector starts the Glue job (`start_indicators_job`); EventBridge rule `stock-glue-succeeded` invokes the alerter; no-new-data edge case verified; `tests/test_collector.py` added (13 tests passing). Six evidence screenshots under `docs/evidence/20261224-pipeline-*`. | [`65b2e95`](https://github.com/PhemieIris/stock-data-lake/commit/65b2e95) |
| **G5** | CloudWatch alarms and ops monitoring | Done | Topic `stock-ops-alarms`; alarms `stock-collector-errors` and `stock-alerter-errors`; rule `stock-glue-failed`; forced-failure test fired the alarm and the email, then returned to `OK`; 7-day retention on all log groups. Six evidence screenshots (`20261224-sns-ops-topic.png` and others). | [`aa1a087`](https://github.com/PhemieIris/stock-data-lake/commit/aa1a087), [`389a368`](https://github.com/PhemieIris/stock-data-lake/commit/389a368) |
| **G6** | Charts to S3 | Done | Glue job renders three-panel PNG charts and writes `curated/charts/ticker=<TICKER>/latest.png` for 5 tickers; matches the local reference charts. Evidence: `20261225-glue-job-params.png`, `20261225-glue-charts-log.png`, `20261225-s3-curated-charts.png`, `20261225-chart-aapl.png`. | [`78a02aa`](https://github.com/PhemieIris/stock-data-lake/commit/78a02aa), [`c02e4ec`](https://github.com/PhemieIris/stock-data-lake/commit/c02e4ec) |
| **G7** | IaC and security review | Done | `iac/foundation.yaml`, `iac/pipeline.yaml`, `iac/package.py`; `cfn-lint` step in CI; test stacks deployed, verified and deleted; `docs/07-security-review.md` completed; clean end-of-session audit (6 screenshots). | [`e7e356a`](https://github.com/PhemieIris/stock-data-lake/commit/e7e356a), [`0b319ff`](https://github.com/PhemieIris/stock-data-lake/commit/0b319ff), [`91124ec`](https://github.com/PhemieIris/stock-data-lake/commit/91124ec), [`26d063b`](https://github.com/PhemieIris/stock-data-lake/commit/26d063b), [`496311a`](https://github.com/PhemieIris/stock-data-lake/commit/496311a) |

Note: G0 and G1 were done in one session, so both commits cover both features.

---

## 3. Implementation Results and Evidence

### 3.1 SNS and Lambda Alerter (G1 and G2)

- **Topic:** `stock-signals` in `us-east-1`, tagged `Project=StockDataLake` and `Owner`, one confirmed email subscription (own address only).
- **Alerter logic** (`lambda/alerter/lambda_function.py`, query in `sql/alerts.sql`):
  - Athena returns the latest row per ticker (`ROW_NUMBER() ... rn = 1`) together with the previous MACD histogram (`LAG(macd_hist)`), so only the newest session is evaluated and the 36 historical crossovers from Q4 do not flood the inbox.
  - RSI rule: above 70 is overbought, below 30 is oversold.
  - MACD rule, aligned with Q4: bullish when `prev_hist < 0 <= hist`; bearish when `prev_hist > 0 >= hist`.
  - One digest email per run covering all tickers; nothing is sent when no rule fires.
  - Idempotency: a marker `s3://stock-lake-haduyanh-001/alerts/dt=<signal date>/signals.json` is written after publishing, and a repeated run for the same trading day is skipped unless `force` is set. The event also accepts `as_of` (replay a past date) and `dry_run`.
- **Live verification (2026-12-24):** invoking `stock-alerter` with `as_of: 2026-10-20` returned `status: sent` (duration `2285.38 ms`, `96 MB` used of `256 MB`). The email `[StockDataLake] 1 ticker(s) with signals on 2026-10-20` reported `AAPL` with a MACD bearish crossover (close `339.50`, RSI `54.21`, MACD `3.561`, signal `3.595`), and a `302.0 B` marker file was stored in S3.
- **Evidence:** `docs/evidence/20261222-lambda-alerter-config.png`, `20261224-lambda-alerter-run.png`, `20261224-alert-email.png`, `20261224-s3-alerts-partition.png`.

### 3.2 End-to-End Wiring (G4)

```
EventBridge cron (stock-collector-daily, DISABLED outside tests)
  -> Lambda stock-collector -> S3 raw/prices/dt=/ticker=/
  -> glue:StartJobRun -> Glue stock-indicators -> S3 curated/indicators/ + curated/charts/
  -> EventBridge stock-glue-succeeded -> Lambda stock-alerter -> Athena (stock-lake-wg) -> SNS stock-signals -> email
Failure path: Glue FAILED/TIMEOUT/ERROR or Lambda Errors -> stock-glue-failed rule / CloudWatch alarms -> SNS stock-ops-alarms
```

- The collector calls `start_indicators_job` only when new raw files were written. It returns `skipped_no_new_data` for zero new files and `skipped_already_running` on `ConcurrentRunsExceededException`.
- **Full automatic chain from a single collector trigger (2026-12-24):** 5 tickers written (`100 rows` each, `2026-08-04` to `2026-12-23`), Glue run `Succeeded` in `37 s` at `0.0625 DPU`, then EventBridge invoked `stock-alerter` automatically (`as_of=2026-12-24`, `tickers_checked=5`, `tickers_with_signals=0`).
- **Result honesty:** the latest trading day had no signal, so the alerter correctly stayed silent (`no_signals`). The real signal email was produced by replaying `2026-10-20` in G2.
- **Edge case:** re-running the collector when all 5 files already existed logged `glue: skipped_no_new_data` and did not start Glue.
- Both `stock-glue-succeeded` and `stock-collector-daily` were returned to `DISABLED` after testing.
- **Evidence:** `docs/evidence/20261224-pipeline-collector-log.png`, `-glue-run.png`, `-alerter-log.png`, `-no-new-data.png`, `-eventbridge-rules-1.png`, `-eventbridge-rules-2.png`.

### 3.3 Athena Workgroup (G3)

- Workgroup `stock-lake-wg`: Athena engine v3, result location `s3://stock-lake-haduyanh-001/athena-results/` with `SSE_S3`, `EnforceWorkGroupConfiguration=true`, `BytesScannedCutoffPerQuery=10485760` (10 MB), tags `Project` and `Owner`.
- Q1 to Q4 (`sql/signals.sql`) and `sql/alerts.sql` ran inside it: 6 completed queries scanning between `5.50 KB` and `23.18 KB`, far below the 10 MB guardrail. The 7-day lifecycle on `athena-results/` still applies.
- The alerter selects the workgroup through the `WORKGROUP` environment variable, so no code change was needed when switching from `primary`.

### 3.4 CloudWatch Alarms and Ops Monitoring (G5)

- Topic `stock-ops-alarms` (separate from signal emails) with a confirmed subscription.
- Alarms `stock-collector-errors` and `stock-alerter-errors`: `Errors >= 1`, 5-minute period, missing data treated as not breaching, actions to `stock-ops-alarms`.
- Rule `stock-glue-failed`: `Glue Job State Change` with `FAILED`, `TIMEOUT` or `ERROR` for `stock-indicators` to `stock-ops-alarms`.
- **Forced-failure test:** setting an invalid Athena workgroup on `stock-alerter` fired `stock-alerter-errors` (`ALARM`) and delivered an alert email; restoring `stock-lake-wg` brought the alarms back to `OK`.
- **Retention:** every log group has 7-day retention. `/aws-glue/python-jobs/error` did not exist yet because the job had never logged an error, so it was pre-created with 7-day retention.

### 3.5 Charts to S3 (G6)

- `render_chart_png` and `upload_charts` were added to `glue/indicators_job.py`, running after the Parquet output. Each chart has three panels: close with SMA 20 and SMA 50, RSI 14 with the 30/70 lines, and MACD with signal and histogram.
- Output: `s3://stock-lake-haduyanh-001/curated/charts/ticker=<TICKER>/latest.png` for `AAPL`, `AMZN`, `GOOGL`, `MSFT` and `TSLA`, kept outside `curated/indicators/` so the Athena table is unaffected. The images match the local reference charts.
- The bucket stays private; only small excerpts are used in reports and the demo, with the data source stated.

### 3.6 Infrastructure as Code and Security Review (G7)

- **Templates:** `iac/foundation.yaml` (private S3 bucket with Block Public Access, SSE-S3 and lifecycle rules, two SNS topics with a topic policy, Athena workgroup, Glue database) and `iac/pipeline.yaml` (two Lambda functions with 7-day log groups, Glue job, three EventBridge rules, CloudWatch alarms). No IAM resources are created: `LabRole` is passed as a parameter, the API key is a `NoEcho` parameter, and tags are applied as stack tags. `iac/package.py` builds the Lambda zips.
- **Audit against live resources:** the pipeline template was cross-checked with the real functions and job (added `OUTPUTSIZE` and `TICKERS`, Glue job arguments, schedule `cron(0 23 ? * MON-FRI *)`, runtime `python3.12`, `256 MB`, timeouts `55 s` and `45 s`).
- **Validation:** `cfn-lint` exits 0 locally and in CI; `ruff check`, `ruff format --check` and `pytest` (`13 passed`) pass. The CI workflow gained a `Lint CloudFormation templates` step, and the pre-commit `check-yaml` hook uses `--unsafe` so CloudFormation tags are accepted.
- **Redeploy test:** test stacks `stock-lake-foundation-cfn` and `stock-lake-pipeline-cfn` (bucket `stock-lake-haduyanh-cfn-001`) were deployed, all resources reached `CREATE_COMPLETE`, EventBridge rules were `DISABLED` as designed, and both stacks and the test artifacts were deleted in the same session.
- **Security review:** `docs/07-security-review.md` was completed against live AWS resources and the Git history, and the full six-section end-of-session audit was clean (`20261225-lab-audit-clean-1..6.png`, personal email masked).
- **Evidence:** `20261225-cfn-lint-pass.png`, `20261225-cloudformation-stack-create.png`, `20261225-cloudformation-stack-verify-(1).png`, `20261225-cloudformation-stack-verify-(2).png`, `20261225-cloudformation-stack-deleted.png`.

---

## 4. Technical Findings

1. **Silent Glue parameter mismatch.** Job parameters on the Console were `--raw_prefix` and `--curated_prefix`, while the script expected `--raw-prefix` and `--out-prefix`. Glue injects extra flags such as `--JOB_NAME`, so the script uses `parse_known_args()` and silently ignored the unknown flags. The job still succeeded in Week 2 only because the script defaults (`raw/prices/`, `curated/indicators/`) matched the intended values. The flags were standardised to `--raw-prefix` and `--curated-prefix` in both `glue/indicators_job.py` and `iac/pipeline.yaml`.
2. **Only the latest session is evaluated.** Combining `ROW_NUMBER` and `LAG` in one Athena query keeps alerts relevant, and an S3 marker per trading day makes reruns safe.
3. **Two trigger types in one pipeline.** The collector starts Glue directly (`StartJobRun`), while the alerter is started by an EventBridge `Glue Job State Change` event, so the alerter only runs on a successful Glue run.
4. **Cost guardrails are measurable.** Queries scanned at most `23.18 KB` against a 10 MB limit, and a Glue run took `37 s` at the smallest capacity.
5. **Replay is needed for demos.** The latest trading day had no signal, so the real alert email was produced by replaying a historical crossover (`as_of`), and this is stated openly in the report.

---

## 5. Problems and Solutions

| Problem | Root Cause | Solution |
| --- | --- | --- |
| `ValueError: numpy.dtype size changed ... Expected 96 from C header, got 88 from PyObject` in the Glue Python Shell job (G6) | Adding only `matplotlib` in `--additional-python-modules` installed a `numpy` 2.x build that is binary-incompatible with the pre-installed libraries. | Pinned `matplotlib,numpy<2,pandas<2.2,pyarrow<16` in the job parameters; the job then ran and wrote all 5 charts. |
| Glue job parameters silently ignored | Console names used underscores and a different flag name; `parse_known_args()` tolerates unknown flags and the defaults hid the problem. | Found while auditing the IaC against the Console; standardised flag names in the script, Console and template. |
| CI Gate 4 (region check) failed with zero matches | `grep` returned exit code 1 under `bash -e` when no non-`us-east-1` string was found. | Reworked the check so "no match" counts as success (CI green on `master`). |
| Pre-commit `check-yaml` rejected CloudFormation templates | Intrinsic tags such as `!Ref` and `!Sub` are not plain YAML. | Added `args: [--unsafe]` to the `check-yaml` hook. |
| `/aws-glue/python-jobs/error` log group missing during the retention check | The job had never logged an error, so AWS had not created the group. | Pre-created the group and set 7-day retention. |

---

## 6. Cost for the Week

- **Recorded spend:** **`$0 of $50` used** (Learner Lab budget panel captured on `2026-12-29`, post-Week 3, at `docs/evidence/20261229-lab-budget-post-week3.png`).
- Services used and why they stay near zero: Lambda and EventBridge within the free tier (rules `DISABLED` outside tests); Glue one on-demand run of `37 s` at `0.0625 DPU` per test; Athena a few KB per query with a 10 MB limit; SNS and CloudWatch alarms within the free tier; CloudFormation has no charge. Test stacks were deleted in the same session.
- **End-of-session audit (2026-12-25, `us-east-1`):** six-part audit clean (`20261225-lab-audit-clean-1..6.png`): no EC2, NAT gateway, Elastic IP, EBS volume or Glue crawler; `stock-collector-daily` and `stock-glue-succeeded` `DISABLED`; log groups with 7-day retention; no leftover CloudFormation stacks.
- `docs/05-risks-and-cost.md` was updated with the Athena workgroup, SNS, CloudWatch alarms, and the charts step.

---

## 7. Known Limitations

- The Alpha Vantage API key is stored in a Lambda environment variable (masked in the console and never committed). Parameter Store or Secrets Manager would be stronger.
- Athena tables are created from `sql/*.sql` after deployment, not by CloudFormation, so the test stack proves infrastructure recreation but not a full data run.
- Glue writes to the shared log groups `/aws-glue/python-jobs/output` and `/aws-glue/python-jobs/error`, which are managed by hand.
- The architecture diagram image still needs to be redrawn to show `StartJobRun`, the `Glue Job State Change` trigger and the ops alarm path (the text in `docs/02-architecture.md` is up to date).

---

## 8. AI-Assisted Parts

All AI-assisted work is logged with reviewer actions in `docs/ai-usage-log.md`.

- **Claude (Claude Sonnet 5.5, claude.ai Project "Cloud Dev"):** drafted the Week 3 plan and the step-by-step guides for G1 to G7; wrote the first versions of `lambda/alerter/lambda_function.py`, `sql/alerts.sql` and `tests/test_alerter.py`; wrote the chart functions used in `glue/indicators_job.py`; drafted `iac/foundation.yaml`, `iac/pipeline.yaml`, `iac/package.py` and `docs/07-security-review.md`; and drafted this report from my worklog. I reviewed the output, made the AWS changes myself, and corrected what did not match reality: the MACD boundary rule, the Glue dependency pins, the Glue job arguments, the collector environment variables and the schedule.
- **Antigravity:** used for G0 housekeeping updates, for aligning the MACD crossover zero-boundary rule in the alerter with Q4, and for adding zero-boundary tests and offline `boto3` stubs. I reviewed the changes and ran `ruff` and `pytest`.
- I can explain every configuration and line of code; the key checks I performed myself were verifying the crossover rule against Q4, running every AWS step, comparing Glue charts with the local reference, auditing the IaC against live resources, and running the security review.

---

## 9. Week 4 Plan

1. **Multi-day end-to-end test:** enable `stock-collector-daily` and `stock-glue-succeeded` for several consecutive trading days, then disable them again; record the outcome for each day, including a weekend or holiday and a quota-exhausted case.
2. **Cost optimisation review:** confirm Parquet, smallest Glue capacity, lifecycle rules and 7-day retention; gather the final per-service cost table.
3. **Architecture diagram:** redraw it to include the collector `StartJobRun`, the Glue event trigger, charts and the ops alarm path.
4. **Final evidence:** refresh the key screenshots (Account ID, Region, time) and finalise the evidence index.
5. **Final report:** architecture, design, results, cost and AI-assisted parts, with commit links.
6. **Demo video (up to 10 minutes)** and **oral exam preparation:** be ready to explain every configuration and line of code, including the alerter rules and the CloudFormation templates.
7. **Cleanup and final cost summary:** delete Glue jobs, Lambda functions, EventBridge rules, log groups, SNS topics, alarms and finally the bucket contents and bucket, after the evidence is saved.
