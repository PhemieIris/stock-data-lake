# Week 4 Plan: Testing, Cost, Report and Cleanup

Period: 2026-12-28 to 2027-01-01 (tentative; confirm the deadline). 2027-01-01 is a holiday, so plan to submit on 2026-12-31.
Target: at least 8 hours, organised by feature.

## H0. Close week 3 feedback (first, about 1.5h)

- [x] Record the week 3 cost in `docs/05-risks-and-cost.md`; the Total row still cites the 2026-12-18 screenshot
- [x] Capture the Learner Lab budget panel and label it with its real capture date (it is not an end-of-week-3 screenshot)
- [*] Add commit links to the week 3 report on the submission system, including 389a368, c02e4ec and 496311a (_Updated in `docs/report/week-03-report.md` and `docs/report/week-03-report.docx`; Week 3 report is not resubmitted on the submission system_)
- [*] Add an "AI-assisted parts" section to the report body (_In project site_)
- [ ] Expand the 2 thin AI log rows on the system to match `docs/ai-usage-log.md`

Done when: all three supervisor items are visible in the repository and on the system.

## H1. Multi-day end-to-end run (about 2h, spread over 28-31 Dec)

- [x] Day 1: enable `stock-collector-daily` and `stock-glue-succeeded`
- [*] Day 2: confirm the schedule still fired after the lab session ended (_Tested 2026-12-29 & 2026-12-30; blocked by organisation SCP `kms:Decrypt` deny when lab session is inactive — documented in `docs/evidence/week4-e2e.md`_)
- [x] Each day: record collector log, Glue run, alerter log, S3 `dt=` partition, email (or "no signal")
- [x] Collect at least 3 consecutive scheduled runs (_2026-12-29, 2026-12-30, 2026-12-31 UTC logged; 2026-12-31 passed end-to-end with active lab session_)
- [x] Disable both rules after the last run (_All project EventBridge rules deleted during cleanup on 2027-01-01 07:41 UTC_)

Output: `docs/evidence/week4-e2e.md`, one row per day.

## H2. Failure cases (about 1.5h)

| Case                                  | How to test                                           | Expected                                     |
| ------------------------------------- | ----------------------------------------------------- | -------------------------------------------- |
| Quota exhausted                       | Unit test with a mocked `Note`/`Information` response | Clear log, no file written, Glue not started |
| No new trading day (weekend, holiday) | Re-run with unchanged prices under a new `dt`         | No duplicate alert email                     |
| Same-day re-run                       | Invoke the collector twice                            | Files skipped, Glue not started              |
| Glue failure                          | Run with a non-existent input prefix                  | Email from `stock-ops-alarms`                |

- [x] Run the four cases and save evidence (_Quota exhausted: `tests/test_collector_quota.py`; Glue failure: `20261229-sns-glue-failed-email.png`; Same-day re-run: `20261231-collector-same-day-rerun.png`; Duplicate alert prevention: per-ticker/per-`trade_date` markers verified in `20261229-alerter-idempotency.png` and `tests/test_alerter.py`_)
- [x] Fix any mismatch and add a unit test for it

## H3. Cost and final evidence (about 1h)

- [x] Cost per service and total for weeks 1-4 (`docs/05-risks-and-cost.md`)
- [x] Evidence with Account ID, Region and time; personal email masked
- [x] Check tags (`Project`, `Owner`) and 7-day log retention (`docs/evidence/20261230-tags-log-retention.png`)
- [x] Update stale text in `README.md`, `docs/01-roadmap.md` and `docs/04-data-design.md`

## H4. Final report (about 2h)

- [x] Architecture, design, results, testing, cost, limitations, AI-assisted parts (`docs/report/Stock-Market-Data-Lake-Final-Report.docx`, `docs/report/week-04-report.md`)
- [x] Commit links for every feature
- [x] Only small data excerpts, with Alpha Vantage named as the source

## H5. Demo video, up to 10 minutes (about 1.5h)

| Minutes | Content                               |
| ------- | ------------------------------------- |
| 0-1     | Goal and architecture diagram         |
| 1-4     | Collector, S3 partitions, Glue run    |
| 4-6     | Athena queries and charts             |
| 6-8     | Alert email, alarms, one failure case |
| 8-10    | IaC, cost, limitations                |

## H6. Oral exam preparation (about 1h)

- [ ] Explain Wilder RSI, EMA and MACD with the hand calculation
- [ ] Explain deduplication by latest `dt`, partition projection and alert idempotency
- [ ] Explain each parameter in `iac/*.yaml`

## H7. Cleanup (only after the video and evidence are saved)

- [x] Ask the supervisor whether resources must stay up for the oral exam (_Full cleanup executed after video and evidence were saved_)
- [x] Delete EventBridge rules, Lambda functions, Glue job, alarms, SNS topics, Athena workgroup, log groups, then the bucket
- [x] Final audit screenshot and final cost (`docs/evidence/20270101-cleanup-audit.png`, `docs/evidence/20270101-lab-budget-end.png` — `$0.1 of $50 used`)

## Cut order if time runs short

Keep H0, H1, H4 and H5. Reduce H2 to the quota and holiday cases, and shorten H6 and the stale-text updates.
