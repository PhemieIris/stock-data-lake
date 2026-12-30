# Week 4 End-to-End Test

| Time (UTC) | Trigger | Collector | Glue | Alerter | Result |
| --- | --- | --- | --- | --- | --- |
| 2026-12-29 23:00 | Schedule | Not invoked (FailedInvocations = 1) | Not run | Not run | FAIL |
| 2026-12-30 08:41 | Temporary schedule (fix test) | 5/5 ok, data to 2026-12-29 | Started | Not checked | PASS (collector) |
| 2026-12-30 09:14 | Manual Glue run | Not run | Started manually | 5 checked, 0 signals | PASS (rule to alerter) |
| 2026-12-30 23:00 | Schedule | | | | |
| 2026-12-31 23:00 | Schedule | | | | |

Note: the test partition `dt=2026-12-30` was deleted so that the scheduled run can write it again.
