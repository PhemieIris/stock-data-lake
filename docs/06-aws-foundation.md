# AWS Learner Lab Foundation (Week 1) - Cost-Safe Guide

Goal: prepare the S3 data lake foundation and capture evidence while keeping Learner Lab spending close to zero.
Every AWS screenshot must show the Account ID, the Region and the time.

## 1. Cost model for this project

Prices below are approximate list prices for orientation only; verify on the AWS pricing pages and watch the budget shown in the Learner Lab panel (it may lag behind real usage, and the amount differs per class).

| Service                                                   | When used     | How it is billed                                                             | Rule                                                                                |
| --------------------------------------------------------- | ------------- | ---------------------------------------------------------------------------- | ----------------------------------------------------------------------------------- |
| S3                                                        | Week 1        | About 0.023 USD per GB-month plus requests                                   | Negligible for this project; keep one bucket, no versioning                         |
| Lambda                                                    | Week 2        | Free tier covers 1M requests and 400k GB-seconds per month                   | 128 to 256 MB, short timeout, do not attach to a VPC                                |
| EventBridge rule                                          | Week 2        | Scheduled rules are free                                                     | Keep the rule disabled when not testing                                             |
| SNS (email)                                               | Week 3        | First 1,000 email notifications per month free                               | Subscribe only your own email                                                       |
| Glue job                                                  | Week 2        | About 0.44 USD per DPU-hour, per-second billing with a short minimum per run | Python Shell at the smallest size, run on demand only                               |
| Glue crawler                                              | Week 2        | Same DPU rate with a 10-minute minimum per run                               | Run on demand, or skip it and define the table with Athena DDL                      |
| Athena                                                    | Week 2        | About 5 USD per TB scanned, 10 MB minimum per query                          | Parquet and partition filters keep scans tiny                                       |
| CloudWatch Logs                                           | Week 2 onward | About 0.50 USD per GB ingested plus storage                                  | Set retention to 7 days on every log group                                          |
| NAT Gateway                                               | Never         | About 0.045 USD per hour plus data, around 32 USD per month                  | Do not create one; keep Lambda outside any VPC so it reaches Alpha Vantage directly |
| EC2, EBS, RDS, load balancers, Elastic IPs, VPC endpoints | Never         | Hourly or monthly charges                                                    | Not needed for this architecture                                                    |

Week 1 uses S3 only. Do not create Glue, Lambda, EC2 or networking resources during the foundation step.

## 2. Before each session

- [x] Start the lab and wait for the green indicator
- [x] Screenshot the Learner Lab panel showing the remaining budget and session timer
- [x] Open the console and select region us-east-1; confirm the Region name in the top bar
- [x] Decide what you will build in this session and write it in the worklog first, so you do not wander into other services

## 3. Foundation steps (console, recommended for the first time)

1. Confirm access: open the S3, Lambda, EventBridge, Glue, Athena and SNS consoles in us-east-1. Only look; do not create anything yet.
2. Confirm the role: IAM console, Roles, search LabRole, note its ARN. Read only; do not create users or roles.
3. Create the bucket (S3, Create bucket):
   - Name: stock-lake-yourname-001 (must be globally unique)
   - Region: us-east-1
   - Object Ownership: ACLs disabled
   - Block Public Access: keep all four options on
   - Bucket Versioning: Disable
   - Default encryption: SSE-S3
   - Tags: Project=StockDataLake, Owner=YourName
4. Create the prefixes raw/, curated/ and athena-results/ (Create folder).
5. Upload one tiny sample file to raw/prices/dt=2026-12-10/ticker=AAPL/data.json.
6. Add a lifecycle rule (bucket, Management, Create lifecycle rule):
   - Scope: prefix athena-results/, action: expire current versions after 7 days
   - A second rule for the whole bucket: delete incomplete multipart uploads after 1 day
7. Take the evidence screenshots (section 6).
8. Delete the sample object once the screenshot is saved, unless you plan to use it within the same session.

## 4. Foundation steps (CLI option)

Use CloudShell or a terminal with the credentials from the Learner Lab panel. Always pass the region explicitly.

```bash
export AWS_REGION=us-east-1
export BUCKET=stock-lake-yourname-001

aws sts get-caller-identity

aws s3api create-bucket --bucket $BUCKET --region $AWS_REGION

aws s3api put-public-access-block --bucket $BUCKET \
  --public-access-block-configuration BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true

aws s3api put-bucket-encryption --bucket $BUCKET \
  --server-side-encryption-configuration '{"Rules":[{"ApplyServerSideEncryptionByDefault":{"SSEAlgorithm":"AES256"}}]}'

aws s3api put-bucket-tagging --bucket $BUCKET \
  --tagging 'TagSet=[{Key=Project,Value=StockDataLake},{Key=Owner,Value=YourName}]'

aws s3api put-bucket-lifecycle-configuration --bucket $BUCKET \
  --lifecycle-configuration '{"Rules":[{"ID":"expire-athena-results","Status":"Enabled","Filter":{"Prefix":"athena-results/"},"Expiration":{"Days":7}},{"ID":"abort-multipart","Status":"Enabled","Filter":{"Prefix":""},"AbortIncompleteMultipartUpload":{"DaysAfterInitiation":1}}]}'

echo '{"sample":"ok"}' > sample.json
aws s3 cp sample.json s3://$BUCKET/raw/prices/dt=2026-12-10/ticker=AAPL/data.json

aws s3 ls s3://$BUCKET/ --recursive
aws s3api get-bucket-tagging --bucket $BUCKET
aws s3api get-public-access-block --bucket $BUCKET
aws s3api get-bucket-encryption --bucket $BUCKET
aws s3api get-bucket-lifecycle-configuration --bucket $BUCKET
```

`aws sts get-caller-identity` prints the Account ID; include it in the first screenshot. If a command is denied, use the console and note the limitation in the worklog.

## 5. End-of-session audit (run every time before closing the lab)

Each command lists resources that can keep costing money. Expected result for week 1: only the S3 bucket exists and every other list is empty.

```bash
export AWS_REGION=us-east-1
export BUCKET=stock-lake-haduyanh-001

echo "=== 1. IDENTITY & TAGGED RESOURCES ==="
aws sts get-caller-identity
aws resourcegroupstaggingapi get-resources --tag-filters Key=Project,Values=StockDataLake --region $AWS_REGION --query "ResourceTagMappingList[].ResourceARN"
echo "=== 2. COMPUTE & NETWORK (CHECK ZERO IDLE COST) ==="
aws ec2 describe-instances --region $AWS_REGION --query "Reservations[].Instances[].[InstanceId,State.Name]"
aws ec2 describe-nat-gateways --region $AWS_REGION --query "NatGateways[].[NatGatewayId,State]"
aws ec2 describe-addresses --region $AWS_REGION
aws ec2 describe-volumes --region $AWS_REGION --query "Volumes[].[VolumeId,State]"
echo "=== 3. SERVERLESS & ORCHESTRATION ==="
aws lambda list-functions --region $AWS_REGION --query "Functions[].[FunctionName,VpcConfig.VpcId]"
aws events list-rules --region $AWS_REGION --query "Rules[].[Name,State]"
aws scheduler list-schedules --region $AWS_REGION --query "Schedules[].[Name,State]"
echo "=== 4. GLUE & ATHENA ==="
aws glue get-jobs --region $AWS_REGION --query "Jobs[].Name"
aws glue get-crawlers --region $AWS_REGION --query "Crawlers[].Name"
aws glue get-job-runs --job-name stock-indicators --region $AWS_REGION --max-items 3 --query "JobRuns[].[Id,JobRunState,StartedOn]"
aws athena list-work-groups --region $AWS_REGION --query "WorkGroups[].[Name,State]"
aws athena get-work-group --work-group stock-lake-wg --region $AWS_REGION --query "WorkGroup.Configuration.{BytesLimit:BytesScannedCutoffPerQuery,Enforce:EnforceWorkGroupConfiguration,Encryption:ResultConfiguration.EncryptionConfiguration.EncryptionOption,Location:ResultConfiguration.OutputLocation}"
echo "=== 5. NOTIFICATIONS & OBSERVABILITY ==="
aws sns list-topics --region $AWS_REGION
aws sns list-subscriptions --region $AWS_REGION --query "Subscriptions[].[TopicArn,Endpoint,SubscriptionArn]"
aws cloudwatch describe-alarms --region $AWS_REGION --query "MetricAlarms[].[AlarmName,StateValue]"
aws logs describe-log-groups --region $AWS_REGION --query "logGroups[].[logGroupName,retentionInDays]"
echo "=== 6. CLOUDFORMATION & S3 ==="
aws cloudformation list-stacks --region $AWS_REGION --stack-status-filter CREATE_COMPLETE UPDATE_COMPLETE CREATE_IN_PROGRESS ROLLBACK_COMPLETE --query "StackSummaries[].[StackName,StackStatus]"
aws s3 ls s3://$BUCKET/ --recursive --summarize | tail -2
aws s3api get-bucket-lifecycle-configuration --bucket $BUCKET --region $AWS_REGION --query "Rules[].[ID,Filter.Prefix,Status,Expiration.Days]" --output table
```

The tag search only finds tagged resources, so keep the other commands too. Also glance at the console in the Regions you might have used by accident (the console sometimes defaults to another Region); anything created there is easy to forget.

Close-out checklist:

- [ ] Audit shows nothing unexpected running
- [ ] EventBridge rules are DISABLED (from week 2)
- [ ] Log groups have 7-day retention (from week 2)
- [ ] Screenshot of the budget at the end of the session
- [ ] Spent amount noted in the worklog
- [ ] Lab session ended

## 6. Evidence checklist

Save screenshots to docs/evidence/ using YYYYMMDD-service-description.png. Each must show the Account ID, Region and time.

- [x] 20261210-lab-budget-start.png
- [x] 20261210-iam-labrole-arn.png
- [x] 20261210-s3-bucket-created.png
- [x] 20261210-s3-block-public-access.png
- [x] 20261210-s3-encryption-tags.png
- [x] 20261210-s3-lifecycle-rules.png
- [x] 20261210-s3-sample-object-partition.png
- [x] 20261210-lab-audit-clean.png
- [x] 20261210-lab-budget-end.png

## 7. Rules for later weeks

- Lambda: never attach to a VPC; set memory to 128 to 256 MB, timeout under 60 seconds; set reserved concurrency to 1 so a bug cannot fan out.
- EventBridge: create the cron rule disabled, enable it for a test, disable it again. One run per day is enough in the final demo.
- Alpha Vantage: backfill once; cache responses; stay inside the free quota.
- Glue: Python Shell at the smallest size; never leave development endpoints or notebooks; never schedule the job during development.
- Crawler: run on demand only, or replace it with a CREATE EXTERNAL TABLE statement plus partition projection in Athena.
- Athena: use a dedicated workgroup with a per-query data scan limit and the athena-results/ output location; query Parquet and filter on partitions.
- CloudWatch: 7-day retention on every log group, no detailed metrics.
- Do not create IAM users or roles; use LabRole everywhere.
- Final cleanup in week 4: delete Glue jobs and crawlers, Lambda functions, EventBridge rules, log groups, SNS topics and finally the bucket contents and the bucket itself after the evidence is saved.
