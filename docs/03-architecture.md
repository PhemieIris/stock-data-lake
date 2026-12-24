# Architecture

## Data flow

```
Alpha Vantage (external, HTTPS)
        |
EventBridge Rule (cron) -> Lambda collector -> S3 raw: raw/prices/dt=YYYY-MM-DD/ticker=XXX/data.json
                                 | (glue:StartJobRun when new raw files are written)
                                 v
                           Glue Job (stock-indicators: MA, RSI, MACD) -> S3 curated: curated/indicators/ticker=XXX/*.parquet
                                 |
                    EventBridge Rule (Glue Job State Change: SUCCEEDED)
                                 |
                                 v
                           Lambda alerter -> Athena (workgroup stock-lake-wg) -> SNS (stock-signals) -> email
                                 |
                           S3 alerts: alerts/dt=YYYY-MM-DD/signals.json
CloudWatch: logs and alarms for Lambda and Glue
```

## Components

| Component                                  | Role                                                     | Notes                                                                                                    |
| ------------------------------------------ | -------------------------------------------------------- | -------------------------------------------------------------------------------------------------------- |
| EventBridge Rule (`stock-collector-daily`) | Runs the collector on a cron schedule after market close | Rule rather than Scheduler to avoid role issues; kept `DISABLED` outside tests                           |
| Lambda collector (`stock-collector`)       | Calls Alpha Vantage, writes JSON to S3 raw, starts Glue  | API key from environment variable; calls `glue:StartJobRun` only when new raw files are written          |
| S3                                         | Data lake: raw, curated, alerts, athena-results          | Private, Block Public Access, SSE-S3 encryption                                                          |
| Glue Data Catalog / Athena DDL             | Registers schema and partitions via partition projection | No Glue Crawler; partition projection on `dt` and `ticker`                                               |
| Glue Job (`stock-indicators`)              | Computes SMA20, SMA50, RSI14, MACD                       | Python Shell (`0.0625 DPU`); triggered by collector via `StartJobRun`                                    |
| EventBridge Rule (`stock-glue-succeeded`)  | Triggers the alerter when `stock-indicators` succeeds    | Matches `Glue Job State Change` (`SUCCEEDED`); kept `DISABLED` outside tests                             |
| Athena                                     | Queries raw and indicator tables                         | Dedicated workgroup `stock-lake-wg` (10 MB per-query scan limit), output to `athena-results/`            |
| Lambda alerter (`stock-alerter`)           | Queries the latest signals and publishes to SNS          | Triggered by the `Glue Job State Change` rule; writes idempotency marker to `alerts/dt=YYYY-MM-DD/`      |
| SNS (`stock-signals`)                      | Sends alert digest emails                                | Conditional alert (publishes only when at least one ticker triggers RSI or MACD crossover)               |
| CloudWatch                                 | Logs and alarms                                          | 7-day log retention on Lambda and Glue log groups                                                        |

## Diagram checklist

- AWS Cloud and Region boundary (us-east-1); Alpha Vantage and the email recipient outside it
- Labels on arrows describing the data (daily price JSON, Parquet indicators, signals)
- Concrete S3 prefixes inside the bucket
- How the Glue job is triggered
- Separate boxes for the collector and alerter Lambda functions
- CloudWatch connected to Lambda and Glue
- Note that LabRole is used
- No VPC or subnets (serverless design)

## Security

- Private bucket, Block Public Access, default encryption
- LabRole only
- API key never committed to Git
- Raw data not committed to Git and not shared publicly (see docs/04-data-source.md)
