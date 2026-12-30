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
