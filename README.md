# Stock Market Data Lake

Cloud Computing course project (term 2, semester 1, 2026-2027). Supervisor: Huynh Xuan Phung. Team: 1 student. Platform: AWS Learner Lab.

Collects public stock prices on a schedule, stores them in an S3 data lake, computes MA, RSI and MACD, queries them with Athena, and sends conditional SNS alerts.

## Where to start

| Topic                                                     | File                                                               |
| --------------------------------------------------------- | ------------------------------------------------------------------ |
| Project overview, decisions, current status, next actions | [CONTEXT.md](CONTEXT.md)                                           |
| Assignment requirements and constraints                   | [docs/00-requirements.md](docs/00-requirements.md)                 |
| 4-week roadmap                                            | [docs/01-roadmap.md](docs/01-roadmap.md)                           |
| Week 1 plan, status and remaining tasks                   | [docs/week_plan/week1-plan.md](docs/week_plan/week1-plan.md)       |
| Architecture                                              | [docs/03-architecture.md](docs/03-architecture.md)                 |
| Data source and Terms of Service review                   | [docs/04-data-source.md](docs/04-data-source.md)                   |
| Data design, schema, indicator formulas, alert rules      | [docs/05-data-design.md](docs/05-data-design.md)                   |
| Risks and cost                                            | [docs/06-risks-and-cost.md](docs/06-risks-and-cost.md)             |
| AWS Learner Lab foundation setup                          | [docs/07-aws-foundation.md](docs/07-aws-foundation.md)             |
| AI usage log                                              | [docs/ai-usage-log.md](docs/ai-usage-log.md)                       |
| Daily worklogs                                            | [docs/worklog/](docs/worklog/)                                     |

## Layout

```
stock-data-lake/
  README.md
  CONTEXT.md
  .env.example
  .gitignore
  docs/
    worklog/
    evidence/
    report/
  local/
  lambda/
  glue/
  iac/
  sql/
```

## Conventions

- Tag every AWS resource with Project=StockDataLake and Owner=<name>.
- Region: us-east-1. Use LabRole only; do not create IAM users or roles.
- Never commit API keys or downloaded market data.
- Documentation and code comments are written in English. Code files carry a single header comment and no inline comments.
