#!/bin/sh
# Runs inside LocalStack once it is ready (/etc/localstack/init/ready.d): the corpus bucket,
# the ingest queue and its dead-letter queue, configured as async-messaging LLD §3 says, and
# the bucket notifying the queue of every new object. CDK creates the same in P6.
set -eu
dlq_url=$(awslocal sqs create-queue --queue-name kosha-ingest-dlq \
  --attributes MessageRetentionPeriod=1209600 --query QueueUrl --output text)
dlq_arn=$(awslocal sqs get-queue-attributes --queue-url "$dlq_url" \
  --attribute-names QueueArn --query Attributes.QueueArn --output text)
queue_url=$(awslocal sqs create-queue --queue-name kosha-ingest --query QueueUrl --output text \
  --attributes "{\"VisibilityTimeout\":\"360\",\"ReceiveMessageWaitTimeSeconds\":\"20\",\"RedrivePolicy\":\"{\\\"deadLetterTargetArn\\\":\\\"$dlq_arn\\\",\\\"maxReceiveCount\\\":\\\"8\\\"}\"}")
queue_arn=$(awslocal sqs get-queue-attributes --queue-url "$queue_url" \
  --attribute-names QueueArn --query Attributes.QueueArn --output text)
awslocal s3api create-bucket --bucket kosha-corpus \
  --create-bucket-configuration LocationConstraint=eu-north-1
awslocal s3api put-bucket-notification-configuration --bucket kosha-corpus \
  --notification-configuration "{\"QueueConfigurations\":[{\"QueueArn\":\"$queue_arn\",\"Events\":[\"s3:ObjectCreated:*\"]}]}"
