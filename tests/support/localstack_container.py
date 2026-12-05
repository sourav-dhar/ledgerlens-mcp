"""A real DynamoDB, S3 and SQS (LocalStack) for the integration suites that test AWS adapters.

Registered once as a plugin from the root ``conftest.py``: one container per session. The
image is read from ``compose.yaml``, so the tests run the digest the local stack runs.
"""

import json
import re
import uuid
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

import boto3
import pytest
from testcontainers.core.container import DockerContainer
from testcontainers.core.wait_strategies import LogMessageWaitStrategy

from mcp_gateway.ratelimit.dynamodb import create_rate_limit_table

if TYPE_CHECKING:
    from mypy_boto3_dynamodb.client import DynamoDBClient
    from mypy_boto3_s3.client import S3Client
    from mypy_boto3_sqs.client import SQSClient

_COMPOSE = Path(__file__).parents[2] / "compose.yaml"
_IMAGE = re.compile(r"^\s+image:\s+(localstack/localstack:\S+)\s*$", re.MULTILINE)
REGION = "eu-north-1"
MAX_RECEIVES = 8
"""The ingest queue's maxReceiveCount: backoffs of 30 s to 15 min across eight receives ride
out about 45 minutes of outage, and a permanent failure still parks in seconds."""


def _localstack_image() -> str:
    match = _IMAGE.search(_COMPOSE.read_text(encoding="utf-8"))
    assert match, f"no localstack image in {_COMPOSE}"
    return match.group(1)


@pytest.fixture(scope="session")
def localstack() -> Iterator[DockerContainer]:
    # A plain container: testcontainers' LocalStackContainer waits with a deprecated helper,
    # and deprecation warnings are errors here.
    container = (
        DockerContainer(_localstack_image())
        .with_exposed_ports(4566)
        .with_env("SERVICES", "dynamodb,s3,sqs")
        .waiting_for(LogMessageWaitStrategy("Ready."))
    )
    with container:
        yield container


@pytest.fixture(scope="session")
def dynamodb_endpoint(localstack: DockerContainer) -> str:
    return f"http://{localstack.get_container_host_ip()}:{localstack.get_exposed_port(4566)}"


@pytest.fixture
def dynamodb(dynamodb_endpoint: str) -> "DynamoDBClient":
    return boto3.client(  # pyright: ignore[reportUnknownMemberType]
        "dynamodb",
        endpoint_url=dynamodb_endpoint,
        region_name=REGION,
        aws_access_key_id="test",
        aws_secret_access_key="test",  # noqa: S106 — LocalStack accepts any credentials
    )


@pytest.fixture
def rate_limit_table(dynamodb: "DynamoDBClient") -> Callable[[], str]:
    """Creates a rate-limit table with its own name, so no test sees another's buckets."""

    def create() -> str:
        name = f"rate-limits-{uuid.uuid4().hex[:12]}"
        create_rate_limit_table(dynamodb, name)
        return name

    return create


@pytest.fixture
def s3(dynamodb_endpoint: str) -> "S3Client":
    return boto3.client(  # pyright: ignore[reportUnknownMemberType]
        "s3",
        endpoint_url=dynamodb_endpoint,
        region_name=REGION,
        aws_access_key_id="test",
        aws_secret_access_key="test",  # noqa: S106 — LocalStack accepts any credentials
    )


@pytest.fixture
def sqs(dynamodb_endpoint: str) -> "SQSClient":
    return boto3.client(  # pyright: ignore[reportUnknownMemberType]
        "sqs",
        endpoint_url=dynamodb_endpoint,
        region_name=REGION,
        aws_access_key_id="test",
        aws_secret_access_key="test",  # noqa: S106 — LocalStack accepts any credentials
    )


@dataclass(frozen=True)
class IngestQueue:
    url: str
    arn: str
    dlq_url: str
    dlq_arn: str


@pytest.fixture
def corpus_bucket(s3: "S3Client") -> str:
    """A bucket of its own per test."""
    name = f"kosha-corpus-{uuid.uuid4().hex[:12]}"
    s3.create_bucket(Bucket=name, CreateBucketConfiguration={"LocationConstraint": REGION})
    return name


@pytest.fixture
def ingest_queue(sqs: "SQSClient") -> IngestQueue:
    """A queue and its dead-letter queue as async-messaging LLD §3 configures them (eight
    receives, then the DLQ), with names of their own per test."""
    suffix = uuid.uuid4().hex[:12]
    dlq_url = sqs.create_queue(QueueName=f"kosha-ingest-dlq-{suffix}")["QueueUrl"]
    dlq_arn = sqs.get_queue_attributes(QueueUrl=dlq_url, AttributeNames=["QueueArn"])["Attributes"][
        "QueueArn"
    ]
    redrive = json.dumps({"deadLetterTargetArn": dlq_arn, "maxReceiveCount": str(MAX_RECEIVES)})
    url = sqs.create_queue(
        QueueName=f"kosha-ingest-{suffix}",
        Attributes={"VisibilityTimeout": "360", "RedrivePolicy": redrive},
    )["QueueUrl"]
    arn = sqs.get_queue_attributes(QueueUrl=url, AttributeNames=["QueueArn"])["Attributes"][
        "QueueArn"
    ]
    return IngestQueue(url=url, arn=arn, dlq_url=dlq_url, dlq_arn=dlq_arn)


@pytest.fixture
def notifying_bucket(s3: "S3Client", corpus_bucket: str, ingest_queue: IngestQueue) -> str:
    """``corpus_bucket``, announcing every new object on ``ingest_queue`` as S3 does in AWS."""
    s3.put_bucket_notification_configuration(
        Bucket=corpus_bucket,
        NotificationConfiguration={
            "QueueConfigurations": [
                {"QueueArn": ingest_queue.arn, "Events": ["s3:ObjectCreated:*"]}
            ]
        },
    )
    return corpus_bucket
