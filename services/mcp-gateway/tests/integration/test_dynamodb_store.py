"""The DynamoDB bucket store against a real DynamoDB (LocalStack).

The conditional write is what lets any number of gateway instances share a bucket without
locks, so it is proved on the real thing: stale writers lose, racing creators have one
winner, items expire on their own, and an unreachable table is a fast, typed failure the
limiter can fall back from.
"""

import asyncio
import time
from collections.abc import Callable
from typing import TYPE_CHECKING

import boto3
import pytest

from mcp_gateway.ratelimit import (
    BucketState,
    Limit,
    Policy,
    RateLimiter,
    StoreUnavailableError,
    build_limiter,
)
from mcp_gateway.ratelimit.dynamodb import DYNAMODB_CONFIG, DynamoDbStore
from mcp_gateway.settings import Settings

if TYPE_CHECKING:
    from mypy_boto3_dynamodb.client import DynamoDBClient

pytestmark = [pytest.mark.integration, pytest.mark.anyio]

POLICY = Policy(principal=Limit(per_minute=60, burst=20), client=Limit(per_minute=300, burst=100))
NOW = 1_800_000_000.0
KEY = "rl#p#console#staff-1"


def _client(endpoint: str) -> "DynamoDBClient":
    return boto3.client(  # pyright: ignore[reportUnknownMemberType]
        "dynamodb",
        endpoint_url=endpoint,
        region_name="eu-north-1",
        aws_access_key_id="test",
        aws_secret_access_key="test",  # noqa: S106
        config=DYNAMODB_CONFIG,
    )


@pytest.fixture
def store(dynamodb_endpoint: str, rate_limit_table: Callable[[], str]) -> DynamoDbStore:
    return DynamoDbStore(_client(dynamodb_endpoint), rate_limit_table())


@pytest.fixture
def unreachable() -> DynamoDbStore:
    return DynamoDbStore(_client("http://127.0.0.1:9"), "no-such-table")


async def test_a_bucket_that_was_never_used_is_absent_and_a_stored_one_reads_back(
    store: DynamoDbStore,
) -> None:
    assert await store.get(KEY) is None

    assert await store.put(KEY, BucketState(12.5, 1_800_000_000_123), seen=None)

    assert await store.get(KEY) == BucketState(12.5, 1_800_000_000_123)


async def test_a_writer_that_read_a_stale_bucket_loses_and_changes_nothing(
    store: DynamoDbStore,
) -> None:
    await store.put(KEY, BucketState(10, 1000), seen=None)
    await store.put(KEY, BucketState(9, 2000), seen=1000)

    stale = await store.put(KEY, BucketState(1, 3000), seen=1000)

    assert not stale
    assert await store.get(KEY) == BucketState(9, 2000)


async def test_of_two_creators_racing_for_a_new_bucket_exactly_one_wins(
    store: DynamoDbStore,
) -> None:
    results = await asyncio.gather(
        *(store.put(KEY, BucketState(float(n), 1000 + n), seen=None) for n in range(8))
    )

    assert results.count(True) == 1


async def test_a_bucket_expires_an_hour_after_it_was_last_used(
    store: DynamoDbStore, dynamodb: "DynamoDBClient"
) -> None:
    await store.put(KEY, BucketState(5, int(time.time() * 1000)), seen=None)

    table_item = _first_item(dynamodb, store.table)

    expires_at = int(table_item["expires_at"]["N"])
    assert time.time() + 3500 < expires_at < time.time() + 3700


def _first_item(dynamodb: "DynamoDBClient", table: str) -> dict[str, dict[str, str]]:
    return dynamodb.scan(TableName=table)["Items"][0]  # pyright: ignore[reportReturnType]


async def test_an_unreachable_table_is_a_quick_typed_failure(unreachable: DynamoDbStore) -> None:
    started = time.monotonic()

    with pytest.raises(StoreUnavailableError):
        await unreachable.get(KEY)
    with pytest.raises(StoreUnavailableError):
        await unreachable.put(KEY, BucketState(1, 1), seen=None)

    assert time.monotonic() - started < 3


async def test_two_gateway_instances_share_one_bucket(
    dynamodb_endpoint: str, rate_limit_table: Callable[[], str]
) -> None:
    table = rate_limit_table()
    first = RateLimiter(DynamoDbStore(_client(dynamodb_endpoint), table), POLICY, clock=lambda: NOW)
    second = RateLimiter(
        DynamoDbStore(_client(dynamodb_endpoint), table), POLICY, clock=lambda: NOW
    )

    spent = [(await first.take(client_id="c", sub="s", weight=1)).allowed for _ in range(15)]
    rest = [(await second.take(client_id="c", sub="s", weight=1)).allowed for _ in range(6)]

    assert spent == [True] * 15
    assert rest == [True] * 5 + [False]
    assert not first.degraded
    assert not second.degraded


async def test_an_unreachable_table_degrades_to_per_instance_limits(
    unreachable: DynamoDbStore,
) -> None:
    limiter = RateLimiter(unreachable, POLICY, clock=lambda: NOW)

    results = [(await limiter.take(client_id="c", sub="s", weight=1)).allowed for _ in range(21)]

    assert results == [True] * 20 + [False]
    assert limiter.degraded


async def test_settings_build_a_limiter_whose_buckets_live_in_the_table(
    monkeypatch: pytest.MonkeyPatch,
    dynamodb_endpoint: str,
    dynamodb: "DynamoDBClient",
    rate_limit_table: Callable[[], str],
) -> None:
    table = rate_limit_table()
    for name, value in {
        "AWS_ENDPOINT_URL_DYNAMODB": dynamodb_endpoint,
        "AWS_DEFAULT_REGION": "eu-north-1",
        "AWS_ACCESS_KEY_ID": "test",
        "AWS_SECRET_ACCESS_KEY": "test",
    }.items():
        monkeypatch.setenv(name, value)

    limiter = build_limiter(Settings(rate_limit_table=table))
    decision = await limiter.take(client_id="console", sub="staff-9", weight=3)

    items = {
        item["pk"].get("S"): float(item["tokens"].get("N", "nan"))
        for item in dynamodb.scan(TableName=table)["Items"]
    }
    assert decision.allowed
    assert items["rl#p#console#staff-9"] == pytest.approx(17.0, abs=0.1)
    assert items["rl#c#console"] == pytest.approx(97.0, abs=0.1)
