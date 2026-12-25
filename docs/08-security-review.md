# Security Review (Week 3)

Run on: YYYY-MM-DD. Region us-east-1. Fill the Result column and keep one screenshot per section in docs/evidence/.

## 1. Data lake bucket

| Check               | Command                                                         | Expected                               | Result |
| ------------------- | --------------------------------------------------------------- | -------------------------------------- | ------ |
| Block Public Access | `aws s3api get-public-access-block --bucket $BUCKET`            | all four options true                  | [ ]    |
| Default encryption  | `aws s3api get-bucket-encryption --bucket $BUCKET`              | AES256 (SSE-S3)                        | [ ]    |
| No bucket policy    | `aws s3api get-bucket-policy --bucket $BUCKET`                  | error NoSuchBucketPolicy               | [ ]    |
| ACLs disabled       | `aws s3api get-bucket-ownership-controls --bucket $BUCKET`      | BucketOwnerEnforced                    | [ ]    |
| Versioning off      | `aws s3api get-bucket-versioning --bucket $BUCKET`              | empty output                           | [ ]    |
| Lifecycle rules     | `aws s3api get-bucket-lifecycle-configuration --bucket $BUCKET` | athena-results 7 days, multipart 1 day | [ ]    |

## 2. Identity and network

| Check            | How                                                                              | Expected            | Result |
| ---------------- | -------------------------------------------------------------------------------- | ------------------- | ------ |
| LabRole only     | Lambda and Glue console, execution role                                          | LabRole everywhere  | [ ]    |
| No VPC           | `aws lambda list-functions --query "Functions[].[FunctionName,VpcConfig.VpcId]"` | VpcId null or empty | [ ]    |
| No NAT, EIP, EC2 | end-of-session audit                                                             | empty lists         | [ ]    |

## 3. Secrets and repository

| Check                  | Command                                 | Expected                 | Result                                     |
| ---------------------- | --------------------------------------- | ------------------------ | ------------------------------------------ | ----------- | --- |
| No key in working tree | `git grep -nIiE "(api[_-]?key           | secret                   | token)[\"' ]_[:=][\"' ]_[A-Za-z0-9]{12,}"` | no real key | [ ] |
| No key in history      | `git log --all --oneline -S"$AV_KEY"`   | no commits               | [ ]                                        |
| Env and data ignored   | `git check-ignore -v .env data/ build/` | all three ignored        | [ ]                                        |
| No market data tracked | `git ls-files data/`                    | empty                    | [ ]                                        |
| Screenshots masked     | review docs/evidence/                   | API key and email masked | [ ]                                        |

## 4. Messaging

| Check                     | Command                                                                       | Expected                            | Result |
| ------------------------- | ----------------------------------------------------------------------------- | ----------------------------------- | ------ |
| Only own email subscribed | `aws sns list-subscriptions --query "Subscriptions[].[TopicArn,Endpoint]"`    | one address                         | [ ]    |
| Ops topic policy          | `aws sns get-topic-attributes --topic-arn $OPS_ARN --query Attributes.Policy` | only events and cloudwatch services | [ ]    |

## 5. Logs and cost controls

| Check             | Command                                                                             | Expected                         | Result |
| ----------------- | ----------------------------------------------------------------------------------- | -------------------------------- | ------ |
| 7-day retention   | `aws logs describe-log-groups --query "logGroups[].[logGroupName,retentionInDays]"` | 7 on every group                 | [ ]    |
| Rules disabled    | `aws events list-rules --query "Rules[].[Name,State]"`                              | cron and glue-succeeded DISABLED | [ ]    |
| Athena scan limit | `aws athena get-work-group --work-group stock-lake-wg`                              | 10485760 bytes, enforced         | [ ]    |

## 6. Terms of use

- [ ] Re-read the live Alpha Vantage Terms of Service before submission and confirm nothing changed (docs/04-data-source.md).
- [ ] Report and video show only small data excerpts and name the source.

## Known limitations (state them in the report)

- The API key lives in a Lambda environment variable (masked in the console). Parameter Store or Secrets Manager would be stronger but is out of scope for the Learner Lab budget and role limits.
- Glue writes to the shared log groups /aws-glue/python-jobs/output and /aws-glue/python-jobs/error, which are not managed by CloudFormation; their retention is set by hand.
- Tables are created from sql/\*.sql after deployment, not by CloudFormation.
