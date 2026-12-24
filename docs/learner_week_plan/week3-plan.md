# Week 3 Plan: Integration, Alerts, Monitoring and IaC

Period: 2026-12-21 to 2026-12-25 (tentative; confirm the official deadline).
Checkpoint (roadmap): fully automatic end-to-end run and a real alert email.
Time budget: at least 8.0 h required, about 9.5 h planned. G6 and G7 can be cut if time runs out.

## 1. Starting point and supervisor feedback

Week 2 is complete (F0 to F6): Lambda `stock-collector` and EventBridge rule `stock-collector-daily` -> S3 raw -> Athena `raw_prices` -> Glue `stock-indicators` -> Parquet -> Athena `indicators` and signal queries. Spend is $0 of $50.

| Supervisor feedback                                                                                                                         | Action in Week 3                                            | Feature    |
| ------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------- | ---------- |
| Add SNS: topic, email subscription, Lambda alerter for RSI > 70 / < 30 and MACD crossover; the project requires 6 services and only 5 exist | Build the alerter and the SNS topic                         | G1, G2     |
| Worklog says branch `main` but the repo uses `master`                                                                                       | Fix the wording in the worklogs and check CI branch filters | G0         |
| Continue: dedicated Athena workgroup, CloudWatch alarms, CloudFormation in `iac/` with cfn-lint                                             | Planned as separate features                                | G3, G5, G7 |
| Reports keep commit links                                                                                                                   | One small commit per feature, link each one in the report   | All        |

## 2. Priority order

G0 housekeeping, G1 SNS, G2 alerter, G3 Athena workgroup, G4 pipeline wiring, G5 CloudWatch alarms, G6 charts, G7 IaC and security review. Cut from the end.

## 3. Target flow

```
EventBridge cron (stock-collector-daily)
  -> Lambda stock-collector -> S3 raw/prices/dt=/ticker=/
  -> glue:StartJobRun (called at the end of the collector)
  -> Glue stock-indicators -> S3 curated/indicators/ticker=/
  -> EventBridge rule (Glue Job State Change, SUCCEEDED)
  -> Lambda stock-alerter -> Athena workgroup (latest signals)
  -> SNS topic stock-signals -> email

Failure path: Glue FAILED/TIMEOUT or Lambda Errors -> CloudWatch alarm / EventBridge -> SNS topic stock-ops-alarms
```

Services used after this week: S3, Lambda, EventBridge, Glue, Athena, SNS (CloudWatch alongside).

## 4. Features

### G0. Housekeeping (0.3 h)

- Run `git branch --show-current`, then replace `main` with `master` in `docs/worklog/week-01.md` and `week-02.md`.
- Check `.github/workflows/ci.yml` and `.pre-commit-config.yaml` for `branches: [main]` filters; make CI run on `master`.
- Align plan paths: the worklog mixes `docs/week_plan/` and `docs/learner_week_plan/`; pick one and fix the links.
- Create `docs/learner_week_plan/week3-plan.md` (this file) and start `docs/worklog/week-03.md`.

Done when: no `main` left in the worklogs, CI triggers on a push to `master`.

### G1. SNS topic and email subscription (0.7 h)

- Create topic `stock-signals` in us-east-1, tags `Project=StockDataLake`, `Owner=<name>`.
- Subscribe only your own email and confirm the link.
- Publish one manual test message from the console.

Done when: subscription status is Confirmed and the test email arrives.
Evidence: `<date>-sns-topic-tags.png`, `<date>-sns-subscription-confirmed.png`, `<date>-sns-test-email.png` (mask the address).

### G2. Lambda alerter (2.0 h)

- `lambda/alerter/lambda_function.py`: standard library plus `boto3`, one header comment, no inline comments, same style as the collector.
- Signal rules (finalize the "tentative" section in `docs/05-data-design.md`):
  - RSI above 70: overbought; below 30: oversold.
  - MACD cross: histogram changes sign between the last two sessions (bullish from negative to positive, bearish the other way).
- Only evaluate the latest `trade_date`, so history does not spam the inbox (Q4 found 36 historical crossovers).
- Query through Athena (`start_query_execution`, poll, `get_query_results`) using the workgroup from G3; add the query to `sql/alerts.sql`.
- Send one digest email per run, grouped by ticker; send nothing when there are no signals (conditional alert).
- Idempotency like the collector: write the payload to `s3://<bucket>/alerts/dt=YYYY-MM-DD/signals.json` and skip publishing if it exists; add an `as_of` date and a `force` flag in the test event to replay a past day that has a known crossover.
- Config via environment variables (topic ARN, workgroup, database). Thresholds stay constants.
- Deploy with `LabRole`, no VPC, 128 to 256 MB, timeout under 60 s, reserved concurrency 1, log retention 7 days.
- Offline tests in `tests/test_alerter.py` for the signal logic (RSI edges, crossover both ways, no-signal case).

Done when: a replayed day with a known crossover produces one email, a second run is skipped, a day without signals sends nothing, `ruff` and `pytest` pass.
Evidence: `<date>-lambda-alerter-config.png`, `<date>-lambda-alerter-run.png`, `<date>-alert-email.png`, `<date>-s3-alerts-partition.png`.

### G3. Athena workgroup (0.7 h)

- Create workgroup `stock-lake-wg`: output `s3://<bucket>/athena-results/`, enforce workgroup settings, per-query data scan limit at the console minimum (10 MB), engine v3.
- Re-run `sql/signals.sql` Q1 to Q4 in this workgroup and keep the 7-day lifecycle on `athena-results/`.
- Save sample queries with the workgroup noted in the file header.

Done when: queries run in `stock-lake-wg` and the result files land in `athena-results/`.
Evidence: `<date>-athena-workgroup-config.png`, `<date>-athena-workgroup-query.png`.

### G4. Wire the pipeline (1.3 h)

- Collector: after all tickers are written, call `glue:StartJobRun` for `stock-indicators`, skipped when nothing new was written or the quota note appeared.
- EventBridge rule `stock-glue-succeeded` on `Glue Job State Change` (`SUCCEEDED`, job `stock-indicators`) targeting `stock-alerter`; create it DISABLED, enable for the test, disable again.
- Run one full chain: trigger the collector once, then confirm Glue, then the alerter.
- Test failure cases: weekend or holiday (no new data), quota exhausted (`Note` / `Information`).

Done when: one manual trigger of the collector ends with Glue SUCCEEDED and the alerter log in CloudWatch, without any extra click.
Evidence: `<date>-pipeline-eventbridge-rules.png`, `<date>-pipeline-glue-run.png`, `<date>-pipeline-alerter-log.png`.

### G5. CloudWatch alarms (0.8 h)

- Create topic `stock-ops-alarms` (same email) so operational alarms do not mix with signal emails.
- Alarms on `Errors >= 1` for `stock-collector` and `stock-alerter` (5 min period), action to `stock-ops-alarms`.
- Glue failures: EventBridge rule on `Glue Job State Change` with `FAILED` or `TIMEOUT` -> SNS (verify whether Python Shell job metrics exist before using a metric alarm).
- Force one failure (for example, a wrong environment variable) to see an alarm fire, then restore it.
- Keep 7-day retention on every log group, including `/aws/lambda/stock-alerter`.

Done when: a forced failure sends an alarm email and all alarms return to OK.
Evidence: `<date>-cloudwatch-alarms-list.png`, `<date>-cloudwatch-alarm-fired.png`.

### G6. Charts to S3 (1.2 h)

- Default: add a final step to `glue/indicators_job.py` that renders the three-panel chart (reuse `plot_ticker` from `local/indicators.py`) and writes PNG to `curated/charts/ticker=XXX/latest.png`; install matplotlib through the job's additional Python modules parameter.
- Fallback if the Python Shell job cannot install matplotlib cheaply: run `local/indicators.py` locally and upload with the CLI, and say so in the report.
- Keep charts private; only small excerpts go in the report and demo.

Done when: five PNG files exist in S3 and match the local charts visually.
Evidence: `<date>-s3-curated-charts.png` plus one chart image.

### G7. IaC and security review (2.0 h)

- `iac/` templates: `s3.yaml`, `lambda.yaml`, `eventbridge.yaml`, `glue.yaml`, `sns.yaml`, `athena.yaml`, `cloudwatch.yaml` (or a smaller set if merged).
- Rules: no IAM resources, `LabRole` ARN as a parameter, `Project` and `Owner` tags on everything, API key as a `NoEcho` parameter and never committed, Lambda code from an S3 artifact prefix.
- Validate with `cfn-lint` locally and add it to CI as a gate.
- Redeploy test: create a test stack with a different bucket name suffix, check it works, then delete the stack. Do not touch the hand-built resources.
- Security review checklist: bucket private with Block Public Access and SSE-S3, `LabRole` only, no secrets in Git (`git grep` for the key), `data/` ignored, log retention 7 days.

Done when: `cfn-lint` passes in CI and one clean stack create/delete succeeds.
Evidence: `<date>-cfn-lint-pass.png`, `<date>-cloudformation-stack-create.png`, `<date>-cloudformation-stack-deleted.png`.

## 5. Open decisions

| #   | Question                   | Default                                                           |
| --- | -------------------------- | ----------------------------------------------------------------- |
| D1  | Who starts the Glue job    | The collector calls `start_job_run` (no extra service)            |
| D2  | Where charts are generated | Inside the Glue job, fallback local upload                        |
| D3  | One SNS topic or two       | Two: `stock-signals` for signals, `stock-ops-alarms` for failures |

## 6. Suggested schedule

| Day       | Work                                                     |
| --------- | -------------------------------------------------------- |
| Mon 21/12 | G0, G1, start G2                                         |
| Tue 22/12 | Finish G2, G3                                            |
| Wed 23/12 | G4, G5                                                   |
| Thu 24/12 | G6, start G7                                             |
| Fri 25/12 | Finish G7, security review, end-of-session audit, report |

## 7. Cost and Learner Lab rules

- Lambda 128 to 256 MB, timeout under 60 s, no VPC, reserved concurrency 1.
- EventBridge rules DISABLED when not testing; one cron run per day in the final demo.
- SNS email only to your own address; Athena only through `stock-lake-wg`; Glue on demand at the smallest size.
- Do not create IAM users or roles; do not leave test stacks running.

Extra end-of-session audit commands for this week:

```bash
aws sns list-topics --region us-east-1
aws cloudwatch describe-alarms --region us-east-1 --query "MetricAlarms[].[AlarmName,StateValue]"
aws cloudformation list-stacks --region us-east-1 --stack-status-filter CREATE_COMPLETE UPDATE_COMPLETE
aws athena list-work-groups --region us-east-1
```

## 8. Risks

| Risk                                               | Mitigation                                                                    |
| -------------------------------------------------- | ----------------------------------------------------------------------------- |
| Alerter spams the inbox                            | Latest date only, one digest, skip-if-exists marker in S3                     |
| No real signal on the demo day                     | Replay a past date with `as_of` and `force`                                   |
| Matplotlib does not install in Python Shell        | Local chart upload fallback (D2)                                              |
| CloudFormation conflicts with hand-built resources | Test stack uses a different suffix; templates never import existing resources |
| Time runs short                                    | Cut G7 first, then G6; G1 to G5 are the checkpoint                            |

## 9. Definition of done for Week 3

- [x] G0: branch wording fixed (`master`), CI runs on `master`
- [x] G1: SNS topic and confirmed email subscription
- [x] G2: alerter sends a conditional email for RSI and MACD signals
- [x] G3: Athena workgroup with scan limit in use
- [ ] G4: automatic end-to-end run and a real alert email
- [ ] G5: CloudWatch alarms tested
- [ ] G6: charts in S3 (or documented fallback)
- [ ] G7: CloudFormation templates pass `cfn-lint` and redeploy once
- [ ] Clean end-of-session audit, budget screenshot, spend noted
- [ ] `docs/ai-usage-log.md` updated as work happens
- [ ] `docs/worklog/week-03.md` with at least 8.0 h and branch `master`
- [ ] `docs/report/week-03-report.md` with a commit link for every finished feature
