"""Rate-limit buckets in DynamoDB (ADR 0015).

One item per bucket: ``pk`` (``rl#p#<client_id>#<sub>`` or ``rl#c#<client_id>``), ``tokens``,
``updated_at`` (epoch milliseconds) and ``expires_at`` (epoch seconds, one hour after the
last use, which the table's TTL deletes). A write is conditional on ``updated_at`` still
being what the caller read, which makes it a compare-and-set without transactions.

boto3 is synchronous, so each call runs on a worker thread, and the client's timeouts are
short with no retries of its own: a slow or failing table must fall back to the instance's
buckets in milliseconds, not stall every tool call.
"""

import asyncio
from typing import TYPE_CHECKING

from botocore.config import Config
from botocore.exceptions import BotoCoreError, ClientError

from mcp_gateway.ratelimit.buckets import BucketState, StoreUnavailableError

if TYPE_CHECKING:
    from mypy_boto3_dynamodb.client import DynamoDBClient

DYNAMODB_CONFIG = Config(
    connect_timeout=0.25,
    read_timeout=0.5,
    retries={"max_attempts": 1},
    max_pool_connections=16,
)
"""Timeouts well inside a tool call's budget; the limiter's own retry is the compare-and-set."""

EXPIRY_S = 3600
"""A bucket idle this long has refilled to full anyway, so DynamoDB may delete it."""


def create_rate_limit_table(client: "DynamoDBClient", name: str) -> None:
    """Create the table the store expects, with TTL on ``expires_at``.

    The shape CDK declares in P6 and compose's init script creates; integration tests use
    this so the three cannot drift apart unnoticed.
    """
    client.create_table(
        TableName=name,
        AttributeDefinitions=[{"AttributeName": "pk", "AttributeType": "S"}],
        KeySchema=[{"AttributeName": "pk", "KeyType": "HASH"}],
        BillingMode="PAY_PER_REQUEST",
    )
    client.update_time_to_live(
        TableName=name,
        TimeToLiveSpecification={"Enabled": True, "AttributeName": "expires_at"},
    )


class DynamoDbStore:
    def __init__(self, client: "DynamoDBClient", table: str) -> None:
        self._client = client
        self.table = table

    async def get(self, key: str) -> BucketState | None:
        try:
            response = await asyncio.to_thread(
                self._client.get_item,
                TableName=self.table,
                Key={"pk": {"S": key}},
                ConsistentRead=True,
            )
        except (BotoCoreError, ClientError) as exc:
            raise _unavailable(exc) from exc
        item = response.get("Item")
        if item is None:
            return None
        tokens = item.get("tokens", {}).get("N")
        updated_at = item.get("updated_at", {}).get("N")
        msg = f"malformed rate-limit item {key}"
        if tokens is None or updated_at is None:
            raise StoreUnavailableError(msg)
        try:
            return BucketState(float(tokens), int(updated_at))
        except ValueError as exc:
            raise StoreUnavailableError(msg) from exc

    async def put(self, key: str, state: BucketState, *, seen: int | None) -> bool:
        condition = "attribute_not_exists(pk)" if seen is None else "updated_at = :seen"
        values = {
            ":tokens": {"N": repr(state.tokens)},
            ":now": {"N": str(state.updated_at_ms)},
            ":expires": {"N": str(state.updated_at_ms // 1000 + EXPIRY_S)},
        }
        if seen is not None:
            values[":seen"] = {"N": str(seen)}
        try:
            await asyncio.to_thread(
                self._client.update_item,
                TableName=self.table,
                Key={"pk": {"S": key}},
                UpdateExpression="SET tokens = :tokens, updated_at = :now, expires_at = :expires",
                ConditionExpression=condition,
                ExpressionAttributeValues=values,
            )
        except ClientError as exc:
            if exc.response.get("Error", {}).get("Code") == "ConditionalCheckFailedException":
                return False
            raise _unavailable(exc) from exc
        except BotoCoreError as exc:
            raise _unavailable(exc) from exc
        return True


def _unavailable(exc: Exception) -> StoreUnavailableError:
    return StoreUnavailableError(f"DynamoDB rate-limit table unavailable: {type(exc).__name__}")
