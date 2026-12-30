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
                           S3 alerts: alerts/dt=<trade_date>/ticker=XXX.json

Failure / ops path:
Lambda Errors >= 1 -> CloudWatch Alarms (stock-collector-errors, stock-alerter-errors) -> SNS (stock-ops-alarms) -> email
Glue Job State Change (FAILED/TIMEOUT/ERROR) -> EventBridge Rule (stock-glue-failed) ---> SNS (stock-ops-alarms) -> email
CloudWatch Logs: 7-day retention on Lambda and Glue log groups
```

## Components

| Component                                  | Role                                                     | Notes                                                                                                    |
| ------------------------------------------ | -------------------------------------------------------- | -------------------------------------------------------------------------------------------------------- |
| EventBridge Rule (`stock-collector-daily`) | Runs the collector on a cron schedule after market close | Rule rather than Scheduler to avoid role issues; invokes `stock-collector` via Lambda resource-based permission (`events.amazonaws.com` scoped to the rule ARN); kept `DISABLED` outside tests |
| Lambda collector (`stock-collector`)       | Calls Alpha Vantage, writes JSON to S3 raw, starts Glue  | API key from environment variable; calls `glue:StartJobRun` only when new raw files are written          |
| S3                                         | Data lake: raw, curated, alerts, athena-results          | Private, Block Public Access, SSE-S3 encryption                                                          |
| Glue Data Catalog / Athena DDL             | Registers schema and partitions via partition projection | No Glue Crawler; partition projection on `dt` and `ticker`                                               |
| Glue Job (`stock-indicators`)              | Computes SMA20, SMA50, RSI14, MACD                       | Python Shell (`0.0625 DPU`); triggered by collector via `StartJobRun`                                    |
| EventBridge Rule (`stock-glue-succeeded`)  | Triggers the alerter when `stock-indicators` succeeds    | Matches `Glue Job State Change` (`SUCCEEDED`); invokes `stock-alerter` via Lambda resource-based permission (`events.amazonaws.com` scoped to the rule ARN); kept `DISABLED` outside tests |
| EventBridge Rule (`stock-glue-failed`)     | Routes Glue job failures to operational alarms           | Matches `Glue Job State Change` (`FAILED`, `TIMEOUT`, `ERROR`) -> `stock-ops-alarms`                     |
| Athena                                     | Queries raw and indicator tables                         | Dedicated workgroup `stock-lake-wg` (10 MB per-query scan limit), output to `athena-results/`            |
| Lambda alerter (`stock-alerter`)           | Queries the latest signals and publishes to SNS          | Triggered by the `Glue Job State Change` rule; writes per-ticker idempotency markers to `alerts/dt=<trade_date>/ticker=XXX.json` |
| SNS (`stock-signals`)                      | Sends alert digest emails                                | Conditional alert (publishes only when at least one ticker triggers RSI or MACD crossover)               |
| SNS (`stock-ops-alarms`)                   | Sends operational failure alarm emails                   | Receives notifications from CloudWatch alarms and `stock-glue-failed` EventBridge rule                   |
| CloudWatch                                 | Logs and metric alarms                                   | 7-day log retention on Lambda/Glue log groups; `Errors >= 1` alarms on `stock-collector`/`stock-alerter` |

IaC: `iac/foundation.yaml` and `iac/pipeline.yaml`.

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
- LabRole only; EventBridge rules invoke Lambda via resource-based permissions (`lambda:InvokeFunction` for `events.amazonaws.com` scoped to each rule ARN) rather than an IAM target role
- API key never committed to Git
- Raw data not committed to Git and not shared publicly (see docs/03-data-source.md)
