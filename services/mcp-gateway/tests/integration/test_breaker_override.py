"""The operator's force-open flag in a real DynamoDB (ADR 0006, resilience LLD §4).

An operator sets `breaker#<dependency>` to `forced: true` and every instance's breaker for it
opens within the cache interval; removing the item or setting it false closes them again. A
store that cannot be read is an error the breaker ignores, in both directions.
"""

import time
from collections.abc import Callable
from typing import TYPE_CHECKING

import boto3
import pytest
from fake_time import FakeClock

from kosha_resilience import BreakerState, CircuitBreaker, CircuitOpen
from mcp_gateway.breaker_override import DynamoDbOverride, OverrideUnavailableError
from mcp_gateway.ratelimit.dynamodb import DYNAMODB_CONFIG

if TYPE_CHECKING:
    from mypy_boto3_dynamodb.client import DynamoDBClient

pytestmark = [pytest.mark.integration, pytest.mark.anyio]


def _client(endpoint: str) -> "DynamoDBClient":
    return boto3.client(  # pyright: ignore[reportUnknownMemberType]
        "dynamodb",
        endpoint_url=endpoint,
        region_name="eu-north-1",
        aws_access_key_id="test",
        aws_secret_access_key="test",  # noqa: S106
        config=DYNAMODB_CONFIG,
    )


class Operator:
    """What a person with access to the table does: set, clear and remove the flag."""

    def __init__(self, client: "DynamoDBClient", table: str, dependency: str) -> None:
        self._client, self._table, self._pk = client, table, f"breaker#{dependency}"

    def force_open(self, *, forced: bool = True) -> None:
        self._client.put_item(
            TableName=self._table, Item={"pk": {"S": self._pk}, "forced": {"BOOL": forced}}
        )

    def remove(self) -> None:
        self._client.delete_item(TableName=self._table, Key={"pk": {"S": self._pk}})


@pytest.fixture
def dependency() -> str:
    return f"dep-{time.time_ns()}"  # the table lives as long as the session: no shared keys


@pytest.fixture
def table(rate_limit_table: Callable[[], str]) -> str:
    return rate_limit_table()  # one table per test, shared by the operator and the adapter


@pytest.fixture
def operator(dynamodb_endpoint: str, table: str, dependency: str) -> Operator:
    return Operator(_client(dynamodb_endpoint), table, dependency)


@pytest.fixture
def override(dynamodb_endpoint: str, table: str, dependency: str) -> DynamoDbOverride:
    return DynamoDbOverride(_client(dynamodb_endpoint), table, dependency)


async def test_no_flag_means_not_forced_and_a_set_flag_reads_back(
    override: DynamoDbOverride, operator: Operator
) -> None:
    assert await override() is False

    operator.force_open()
    assert await override() is True

    operator.force_open(forced=False)
    assert await override() is False

    operator.force_open()
    operator.remove()
    assert await override() is False


async def test_an_unreachable_table_is_a_typed_error_not_a_hang() -> None:
    unreachable = DynamoDbOverride(_client("http://127.0.0.1:9"), "no-such-table", "core-api")

    started = time.monotonic()
    with pytest.raises(OverrideUnavailableError):
        await unreachable()

    assert time.monotonic() - started < 3


async def test_the_operator_forces_a_real_breaker_open_and_closes_it_again(
    override: DynamoDbOverride, operator: Operator
) -> None:
    clock = FakeClock()
    circuit = CircuitBreaker(
        "core-api", window=4, failure_threshold=0.5, open_for_s=15.0, clock=clock, override=override
    )

    async def healthy() -> str:
        return "ok"

    assert await circuit.call(healthy) == "ok"

    operator.force_open()
    clock.advance(5.0)  # past the five-second cache
    with pytest.raises(CircuitOpen) as refused:
        await circuit.call(healthy)
    assert refused.value.forced
    assert circuit.state is BreakerState.FORCED_OPEN

    operator.remove()
    clock.advance(5.0)
    assert await circuit.call(healthy) == "ok"
    assert circuit.state is BreakerState.CLOSED
