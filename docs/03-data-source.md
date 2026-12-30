# Data Source: Alpha Vantage

Decision: Alpha Vantage selected on 2026-12-08.

Terms of Service: https://www.alphavantage.co/terms_of_service/
Reviewed on: 2026-12-10 (copy retrieved by the assistant dated 2026-12-09; reread the live page before submission to confirm it has not changed).
This is a study summary, not legal advice.

## Terms review

| Topic                          | What the Terms say                                                                                                                                                                                                                                                                                         |
| ------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Permitted use                  | Personal, non-commercial use (section 2a)                                                                                                                                                                                                                                                                  |
| Activities counted as personal | Investment analysis, research, testing, monitoring and other private, individual activities (section 2a-i)                                                                                                                                                                                                 |
| Commercial use                 | Use on behalf of an organisation; use that goes beyond private individual activities; providing the information to other people or entities as part of any commercial activity; current employment or affiliation with a financial advisory, insurance, investment, brokerage or similar firm (section 2a) |
| Licence                        | Non-exclusive, non-sublicensable, non-transferable, non-assignable, revocable; effective when the user clicks "Get Free API Key" (section 3)                                                                                                                                                               |
| Restrictions                   | No reverse engineering of the platform, content or related software (section 4)                                                                                                                                                                                                                            |
| Rate limits                    | Not stated in the Terms; see the API documentation and support pages                                                                                                                                                                                                                                       |
| Redistribution of data         | Not addressed explicitly; the commercial-use criteria suggest not making the data available to others                                                                                                                                                                                                      |
| Warranty                       | Provided as is, no guarantee of accuracy or availability (section 10)                                                                                                                                                                                                                                      |

## Compliance decisions for this project

- Use only a personal free API key and only for this coursework.
- Student status and the absence of any finance-industry affiliation should be confirmed by the student against section 2a-iv.
- Keep the S3 bucket private and send SNS alerts only to the student's own email.
- Do not commit downloaded market data to Git or publish it; commit only code and sample payloads with a few rows if needed.
- In the report and demo video, show only small excerpts of data and state the source.
- Do not use Alpha Vantage indicator endpoints; compute indicators from daily prices.

## Technical notes (verify against the API documentation)

- Free tier limit has been about 25 requests per day, so five tickers per day leaves room for testing.
- TIME_SERIES_DAILY with outputsize=compact returns about the latest 100 trading days, enough for SMA50 and MACD.
- outputsize=full may require a premium plan; test with the real key and record the result here.
- Quota, premium and key problems return HTTP 200 with a Note or Information field; error handling must inspect the body.

## Verification log (fill in)

- [x] API key obtained on: https://www.alphavantage.co/support/#api-key
- [x] Live test run on: docs/evidence/20261210-alphavantage-test-api.png
- [x] outputsize=full result: Blocked on Free tier (premium feature). Tested `AAPL` on 2026-12-17 via `local/collector.py --tickers AAPL --outputsize full --force`; API returned `Information`: "The outputsize=full parameter value is a premium feature for the TIME_SERIES_DAILY endpoint." Using `outputsize=compact` (~100 sessions) instead. Evidence: `docs/evidence/20261217-alphavantage-outputsize-full.png`.
- [x] Observed daily request limit: Documented Free tier limit is typically 25 requests/day. On 2026-12-17, the pipeline consumed 5 requests for the 5-ticker backfill (`AAPL`, `MSFT`, `GOOGL`, `AMZN`, `TSLA`) plus 1 request for the `outputsize=full` test; subsequent re-runs consumed 0 requests thanks to idempotency (`skipped (file exists)`). Quota-limit response was not intentionally triggered to preserve remaining daily quota.

## Tickers

AAPL, MSFT, GOOGL, AMZN, TSLA (end-of-day, once per day).
