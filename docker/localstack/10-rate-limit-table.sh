#!/bin/sh
# Runs inside LocalStack once it is ready (/etc/localstack/init/ready.d). The same table
# definition as `RATE_LIMIT_TABLE` in mcp_gateway.ratelimit.dynamodb; CDK creates it in P6.
set -eu
awslocal dynamodb create-table \
  --table-name kosha-rate-limits \
  --attribute-definitions AttributeName=pk,AttributeType=S \
  --key-schema AttributeName=pk,KeyType=HASH \
  --billing-mode PAY_PER_REQUEST
awslocal dynamodb update-time-to-live \
  --table-name kosha-rate-limits \
  --time-to-live-specification Enabled=true,AttributeName=expires_at
