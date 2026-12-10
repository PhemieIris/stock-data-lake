# AWS Learner Lab Foundation (Week 1)

Goal: prepare the S3 data lake foundation and capture evidence. Every screenshot must show the Account ID, the Region and the time.

## Checklist

- [ ] Start the lab and note the remaining budget (screenshot of the Learner Lab panel)
- [ ] Select region us-east-1 in the console
- [ ] Confirm access to S3, Lambda, EventBridge, Glue, Athena and SNS consoles
- [ ] Confirm LabRole exists (IAM console, read only) and note its ARN
- [ ] Create the S3 bucket
- [ ] Enable Block Public Access
- [ ] Enable default encryption (SSE-S3)
- [ ] Add tags Project=StockDataLake and Owner=<name>
- [ ] Upload a sample object to raw/prices/dt=YYYY-MM-DD/ticker=AAPL/
- [ ] Save screenshots to docs/evidence/ using the pattern YYYYMMDD-service-description.png
- [ ] Record the bucket name in .env (S3_BUCKET) and in CONTEXT.md

## CLI option (CloudShell, or a terminal using the credentials from the Learner Lab panel)

Replace the bucket name with a globally unique value.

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

echo '{"sample":"ok"}' > sample.json
aws s3 cp sample.json s3://$BUCKET/raw/prices/dt=2026-12-10/ticker=AAPL/data.json

aws s3 ls s3://$BUCKET/ --recursive
aws s3api get-bucket-tagging --bucket $BUCKET
aws s3api get-public-access-block --bucket $BUCKET
aws s3api get-bucket-encryption --bucket $BUCKET
```

`aws sts get-caller-identity` prints the Account ID; include it in the first screenshot.

## Notes

- If a command is denied, use the console instead and record the limitation in the worklog.
- Credentials from the Learner Lab expire when the session ends; restart the lab and refresh credentials as needed.
- A bucket with a few small objects costs almost nothing; delete the sample object when it is no longer needed.
- Do not create IAM users or roles. Later services (Lambda, Glue, EventBridge) use LabRole.
- Stretch if time remains: create the Lambda collector from local/collector.py and an EventBridge rule, keeping the rule disabled when not in use.
