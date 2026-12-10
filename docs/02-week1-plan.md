# Week 1 Plan and Status (2026-12-08 to 2026-12-11)

Report due: 2026-12-11. Learner Lab is available, so the AWS foundation is part of week 1.

## Deliverables

1. Worklog with role, hours and AI-assisted parts (at least 8 hours in the week)
2. Architecture diagram
3. Design documentation: data source and terms review, tickers, schema, partitioning, indicator formulas
4. Git repository with the folder structure and working local scripts
5. AWS foundation with screenshots showing Account ID, Region and time

## Status check

Status is derived from what has been produced in the planning sessions. Items marked "verify" cannot be confirmed from the documentation alone; tick them only when evidence exists.

| #   | Task                                  | Status                | Evidence                                         |
| --- | ------------------------------------- | --------------------- | ------------------------------------------------ |
| 1   | Requirements analysis                 | Done                  | docs/00-requirements.md                          |
| 2   | 4-week roadmap                        | Done                  | docs/01-roadmap.md                               |
| 3   | Data source selection                 | Done (Alpha Vantage)  | docs/04-data-source.md                           |
| 4   | Terms of Service review               | Done                  | docs/04-data-source.md                           |
| 5   | Repository skeleton and documentation | Done                  | this repository                                  |
| 6   | local/test_api.py                     | Done                  | local/test_api.py                                |
| 7   | API key obtained                      | Done                  |                                                  |
| 8   | test_api.py run against live API      | Done                  | docs/evidence/20261210-alphavantage-test-api.png |
| 9   | Git repository created and pushed     | Done                  |                                                  |
| 10  | Architecture diagram                  | Done                  | docs/report/                                     |
| 11  | AWS foundation in Learner Lab         | Done                  | docs/07-aws-foundation.md                        |
| 12  | local/collector.py                    | Not started (stretch) |                                                  |
| 13  | local/indicators.py                   | Not started (stretch) |                                                  |
| 14  | Worklogs with real hours              | Verify                | docs/worklog/                                    |
| 15  | Report submission                     | Not started           |                                                  |

## Remaining tasks

Stretch (reduces week 2 load):

1. local/collector.py: fetch the five tickers and write data/raw/prices/dt=YYYY-MM-DD/ticker=XXX/data.json.
2. local/indicators.py: SMA20, SMA50, RSI14 (Wilder), MACD (12, 26, 9) with pandas; this becomes the reference for the Glue job.
3. Deploy the collector as a Lambda function early if the foundation is finished (otherwise week 2).
