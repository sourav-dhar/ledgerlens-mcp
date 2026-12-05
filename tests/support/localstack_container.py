"""A real DynamoDB (LocalStack) for the integration suites that test AWS adapters.

Registered once as a plugin from the root ``conftest.py``: one container per session. The
image is read from ``compose.yaml``, so the tests run the digest the local stack runs.
"""

import re
import uuid
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import TYPE_CHECKING

import boto3
import pytest
from testcontainers.core.container import DockerContainer
from testcontainers.core.wait_strategies import LogMessageWaitStrategy

from mcp_gateway.ratelimit.dynamodb import create_rate_limit_table

if TYPE_CHECKING:
    from mypy_boto3_dynamodb.client import DynamoDBClient

_COMPOSE = Path(__file__).parents[2] / "compose.yaml"
_IMAGE = re.compile(r"^\s+image:\s+(localstack/localstack:\S+)\s*$", re.MULTILINE)
REGION = "eu-north-1"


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
        .with_env("SERVICES", "dynamodb")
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
