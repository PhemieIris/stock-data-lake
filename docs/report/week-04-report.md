# Week 4 Progress Report — Stock Market Data Lake (Draft)

- **Student:** Hà Duy Anh — `24110072` (Solo — all roles: design, development, deployment, testing, reporting)
- **Course:** Cloud Computing, Term 2, Semester 1, 2026–2027
- **Supervisor:** Huỳnh Xuân Phụng
- **Reporting Period:** Week 4 (2026-12-28 to 2026-12-31)
- **Repository:** [PhemieIris/stock-data-lake](https://github.com/PhemieIris/stock-data-lake) (branch: `master`)
- **AWS Environment:** AWS Academy Learner Lab (`us-east-1`, Account ID `2111-2553-3105`, `LabRole` only)

---

## Testing and Incidents

### Scheduled execution failure and fix

The first scheduled run of the multi-day test (2026-12-29 23:00 UTC) did not execute. CloudWatch metrics for `stock-collector-daily` showed TriggeredRules = 1, Invocations = 1 and FailedInvocations = 1, and the collector had no log entry.

The rule target invoked Lambda through `LabRole`, and the function had no resource-based policy. The suspected cause is that this role could not be used after the lab session ended; the metrics do not state the exact error.

Fix: allow `events.amazonaws.com` to invoke the function, restricted to the rule ARN, and remove `RoleArn` from the target. The same change was applied to the `stock-glue-succeeded` rule and `stock-alerter`. Both paths worked in tests during an active session. Behaviour with the session ended is still to be confirmed by the next scheduled run.

Monitoring gap: the `stock-collector-errors` alarm watches Lambda errors, so it cannot detect a run where Lambda is never invoked. An alarm on the rule's FailedInvocations metric would cover this case.

The second scheduled run (2026-12-30 23:00 UTC) also failed. This time Lambda recorded one error but no invocation metric and no log entry, and the `stock-collector-errors` alarm sent an email. A manual invocation at 23:13 UTC succeeded end to end.

Root cause of the 2026-12-30 failure: CloudTrail shows that `stock-collector`, running as `LabRole`, was denied `kms:Decrypt` at 23:00:06 UTC by an explicit deny in a service control policy. Lambda needs this call to decrypt its environment variables, so the function failed before any code ran and wrote no log. The deny is consistent with the lab session having ended (inferred, not stated in the log). The policy is managed by the lab organisation and cannot be changed by students. Scheduled execution is therefore only expected to work while a lab session is active.

The third scheduled run (2026-12-31 23:00 UTC / 2027-01-01 06:00 VN), with the lab session active (started at 05:50 VN), succeeded end to end (`docs/evidence/20270101-scheduled-e2e-run.png`): `stock-collector` wrote 5/5 tickers to `dt=2026-12-31`, `stock-indicators` finished with `SUCCEEDED` in 38s, and `stock-alerter` checked 5 tickers with 0 signals. Note: AAPL, MSFT, GOOGL, and AMZN had data through 2026-12-31, whereas TSLA only had data through 2026-12-30 because the upstream data source returned delayed data (the pipeline was not re-run).

---

## Cost

Budget panel on 2026-12-31 (about 06:00 VN): **$0.1 of $50 used** (`docs/evidence/20261231-lab-budget-start.png`). End-of-test reading on 2027-01-01 (06:17 VN): **$0.1 of $50 used** (`docs/evidence/20270101-lab-budget-end.png`). Previous readings: $0 (2026-12-18, 2026-12-29). The panel does not show a per-service breakdown and may lag.
