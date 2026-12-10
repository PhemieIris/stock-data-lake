# Assignment Requirements

## Functional

- [ ] Lambda collects stock prices on a schedule (EventBridge) and writes to S3 partitioned by day and ticker
- [ ] Glue job computes MA, RSI and MACD
- [ ] Athena queries both raw and indicator data
- [ ] Charts
- [ ] Conditional SNS alerts

## Environment constraints (AWS Learner Lab)

| Item | Rule |
|---|---|
| Region | us-east-1 or us-west-2 |
| IAM | Use LabRole / LabInstanceProfile; do not create IAM users or roles |
| EC2 (if used) | nano to large; at most 9 instances and 32 vCPU per region |
| EBS | At most 100 GB (gp2 or gp3) |
| Tags | Project, Owner |
| Cleanup | Stop or delete resources after each session; report final cost |

## Data

- Public sources only, in compliance with their terms of use.

## Deliverables

- Weekly worklog with role and hours (at least 8 hours per week)
- State which parts were AI-assisted; explain every configuration and line of code at the oral exam
- Evidence: screenshots (Account ID, Region, time), code and templates in Git, report and architecture diagram, demo video up to 10 minutes

## Extension path (not required in Phase 1)

- Phase 2: strategy backtesting on EMR
- Phase 3: forecasting models (LSTM, XGBoost) on SageMaker
- Research: strategy risk assessment
- Keep the curated schema clean and the IaC reusable.

## Phase 1 definition of done

- [ ] Scheduled Lambda collection, partitions follow dt=/ticker=
- [ ] Glue output for MA, RSI and MACD matches the local reference calculation
- [ ] Athena can query raw and indicator tables
- [ ] Charts and conditional SNS email alerts
- [ ] CloudWatch logs and alarms, complete tags, IaC redeployable
- [ ] Report, diagram, video, worklogs and cost report
