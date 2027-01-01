# Security Review (Week 3)

Run on: `2026-12-25` | Region: `us-east-1` | Keep one screenshot per section in `docs/evidence/`.

## 1. Data lake bucket

| Check               | Command                                                         | Expected                                  | Result                                                                                                              |
| ------------------- | --------------------------------------------------------------- | ----------------------------------------- | ------------------------------------------------------------------------------------------------------------------- |
| Block Public Access | `aws s3api get-public-access-block --bucket $BUCKET`            | All four options `true`                   | `[x]` All four options `true` (`BlockPublicAcls`, `IgnorePublicAcls`, `BlockPublicPolicy`, `RestrictPublicBuckets`) |
| Default encryption  | `aws s3api get-bucket-encryption --bucket $BUCKET`              | `AES256` (SSE-S3)                         | `[x]` `SSEAlgorithm: "AES256"`                                                                                      |
| No bucket policy    | `aws s3api get-bucket-policy --bucket $BUCKET`                  | Error `NoSuchBucketPolicy`                | `[x]` `NoSuchBucketPolicy` (no bucket policy exists)                                                                |
| ACLs disabled       | `aws s3api get-bucket-ownership-controls --bucket $BUCKET`      | `BucketOwnerEnforced`                     | `[x]` `ObjectOwnership: "BucketOwnerEnforced"`                                                                      |
| Versioning off      | `aws s3api get-bucket-versioning --bucket $BUCKET`              | Empty output                              | `[x]` Empty output                                                                                                  |
| Lifecycle rules     | `aws s3api get-bucket-lifecycle-configuration --bucket $BUCKET` | `athena-results/` 7 days, multipart 1 day | `[x]` `Expiration.Days: 7`, `DaysAfterInitiation: 1`                                                                |

## 2. Identity and network

| Check            | How                                                                              | Expected              | Result                     |
| ---------------- | -------------------------------------------------------------------------------- | --------------------- | -------------------------- |
| LabRole only     | Lambda and Glue console, execution role                                          | `LabRole` everywhere  | `[x]` `LabRole` everywhere |
| No VPC           | `aws lambda list-functions --query "Functions[].[FunctionName,VpcConfig.VpcId]"` | `VpcId` null or empty | `[x]` Empty                |
| No NAT, EIP, EC2 | End-of-session audit                                                             | Empty lists           | `[x]` Confirm              |

## 3. Secrets and repository

| Check                  | Command                                                                           | Expected                   | Result                                                                  |
| ---------------------- | --------------------------------------------------------------------------------- | -------------------------- | ----------------------------------------------------------------------- |
| No key in working tree | `git grep -nIiE "(api[_-]?key\|secret\|token)[\"' ]*[:=][\"' ]*[A-Za-z0-9]{12,}"` | No real key                | `[x]` No key                                                            |
| No key in history      | `git log --all --oneline -S"$AV_KEY"`                                             | No commits                 | `[x]` No key                                                            |
| Env and data ignored   | `git check-ignore -v --no-index .env data/ build/`                                | All three ignored          | `[x]` `.gitignore:1:.env`, `.gitignore:6:data/`, `.gitignore:10:build/` |
| No market data tracked | `git ls-files data/`                                                              | Empty (or `.gitkeep` only) | `[x]` `data/.gitkeep` only                                              |
| Screenshots masked     | Review `docs/evidence/`                                                           | API key and email masked   | `[x]` Masked                                                            |

## 4. Messaging

| Check                     | Command                                                                       | Expected                                | Result                   |
| ------------------------- | ----------------------------------------------------------------------------- | --------------------------------------- | ------------------------ |
| Only own email subscribed | `aws sns list-subscriptions --query "Subscriptions[].[TopicArn,Endpoint]"`    | One address                             | `[x]` `anh***@gmail.com` |
| Ops topic policy          | `aws sns get-topic-attributes --topic-arn $OPS_ARN --query Attributes.Policy` | Only `events` and `cloudwatch` services | `[x]`                    |

## 5. Logs and cost controls

| Check             | Command                                                                             | Expected                             | Result                                       |
| ----------------- | ----------------------------------------------------------------------------------- | ------------------------------------ | -------------------------------------------- |
| 7-day retention   | `aws logs describe-log-groups --query "logGroups[].[logGroupName,retentionInDays]"` | `7` on every group                   | `[x]` `7` on every group                     |
| Rules disabled    | `aws events list-rules --query "Rules[].[Name,State]"`                              | Cron and `glue-succeeded` `DISABLED` | `[x]` Both `DISABLED`                        |
| Athena scan limit | `aws athena get-work-group --work-group stock-lake-wg`                              | `10485760` bytes, enforced           | `[x]` `BytesScannedCutoffPerQuery: 10485760` |

## 6. Terms of use

- [x] Re-read the live Alpha Vantage Terms of Service before submission and confirm nothing changed (`docs/03-data-source.md`).
- [x] Report and video show only small data excerpts and name the source.

## Known limitations (state them in the report)

- The API key lives in a Lambda environment variable (masked in the console). Parameter Store or Secrets Manager would be stronger but is out of scope for the Learner Lab budget and role limits.
- Glue writes to the shared log groups `/aws-glue/python-jobs/output` and `/aws-glue/python-jobs/error`, which are not managed by CloudFormation; their retention is set by hand.
- Tables are created from `sql/*.sql` after deployment, not by CloudFormation.
