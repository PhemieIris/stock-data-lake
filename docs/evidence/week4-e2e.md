# Week 4 End-to-End Test

| Time (UTC) | Trigger | Collector | Glue | Alerter | Result |
| --- | --- | --- | --- | --- | --- |
| 2026-12-29 23:00 | Schedule | Not invoked (FailedInvocations = 1) | Not run | Not run | FAIL |
| 2026-12-30 08:41 | Temporary schedule (fix test) | 5/5 ok, data to 2026-12-29 | Started | Not checked | PASS (collector) |
| 2026-12-30 09:14 | Manual Glue run | Not run | Started manually | 5 checked, 0 signals | PASS (rule to alerter) |
| 2026-12-30 23:00 | Schedule | Error (no log; CloudTrail: `kms:Decrypt` denied by SCP; `stock-collector-errors` alarm emailed at 23:01 UTC) | Not run | Not run | FAIL (SCP deny while lab session ended) |
| 2026-12-30 23:13 | Manual invoke (active session) | 5/5 ok, data to 2026-12-30 (`dt=2026-12-30`) | `SUCCEEDED` (41s) | 5 checked, 0 signals | PASS (manual E2E; alarm returned `OK` at 23:14 UTC) |
| 2026-12-30 23:22 | Manual re-invoke (H2 same-day re-run) | 5/5 `skipped (file exists)` | `skipped_no_new_data` | Not run | PASS (idempotent re-run) |
| 2026-12-31 23:00 | Schedule (lab session active) | 5/5 ok (`dt=2026-12-31`: AAPL, MSFT, GOOGL, AMZN to 2026-12-31; TSLA to 2026-12-30) | `SUCCEEDED` (38s) | 5 checked, 0 signals | PASS (scheduled E2E) |

Notes:
- The test partition `dt=2026-12-30` was deleted so that the scheduled run could write it again.
- For the `2026-12-31 23:00 UTC` (`2027-01-01 06:00 VN`) scheduled run, the Learner Lab session was started at `05:50 VN` (`lab session active`). Evidence: `docs/evidence/20270101-scheduled-e2e-run.png`.
- Upstream data source lag: Alpha Vantage returned data through `2026-12-31` for AAPL, MSFT, GOOGL, and AMZN, while TSLA only had data through `2026-12-30` (source returned delayed data; run was not re-executed).
- Lab budget end (`2027-01-01 06:17 VN` / `2026-12-31 23:17 UTC`): **$0.1 of $50 used** (`docs/evidence/20270101-lab-budget-end.png`).
