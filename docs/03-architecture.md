# Architecture

## Data flow

```
Alpha Vantage (external, HTTPS)
        |
EventBridge Rule (cron) -> Lambda collector -> S3 raw: raw/prices/dt=YYYY-MM-DD/ticker=XXX/data.json
                                                    |
                              Glue Crawler / Data Catalog (raw table)
                                                    |
                              Glue Job (MA, RSI, MACD) -> S3 curated: curated/indicators/ticker=XXX/*.parquet
                                                    |
                                      Athena (workgroup, queries)
                                       |                      |
                              Charts (PNG to S3)      Lambda alerter -> SNS -> email
CloudWatch: logs and alarms for Lambda and Glue
```

## Components

| Component                | Role                                                     | Notes                                            |
| ------------------------ | -------------------------------------------------------- | ------------------------------------------------ |
| EventBridge Rule         | Runs the collector on a cron schedule after market close | Rule rather than Scheduler to avoid role issues  |
| Lambda collector         | Calls Alpha Vantage and writes JSON to S3 raw            | API key from environment variable                |
| S3                       | Data lake: raw, curated, athena-results                  | Private, Block Public Access, default encryption |
| Glue Crawler and Catalog | Registers schema and partitions of the raw table         |                                                  |
| Glue Job                 | Computes SMA20, SMA50, RSI14, MACD                       | Python Shell with pandas (proposal)              |
| Athena                   | Queries raw and indicator tables                         | Dedicated workgroup, output to athena-results/   |
| Lambda alerter           | Queries the latest signals and publishes to SNS          | Triggered when the Glue job succeeds             |
| SNS                      | Sends alert emails                                       |                                                  |
| CloudWatch               | Logs and alarms                                          |                                                  |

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
