"""The operator's force-open flag for a dependency's breaker, read from DynamoDB (ADR 0006).

An operator who already knows a dependency is down sets ``breaker#<dependency>`` to
``forced: true`` and every instance's breaker for it opens within the breaker's cache
interval, without each instance having to rediscover the outage. The item lives in the
rate-limit table (the same ``pk`` key; it has no TTL, so it stays until the operator removes
it). boto3 is synchronous, so the read runs on a worker thread, under the short timeouts the
rest of the gateway's DynamoDB use shares.
"""

import asyncio
from typing import TYPE_CHECKING

from botocore.exceptions import BotoCoreError, ClientError

if TYPE_CHECKING:
    from mypy_boto3_dynamodb.client import DynamoDBClient


class OverrideUnavailableError(Exception):
    """The flag could not be read, which the breaker treats as no news either way."""


class DynamoDbOverride:
    """``await override()`` is ``True`` while the operator has the dependency forced open."""

    def __init__(self, client: "DynamoDBClient", table: str, dependency: str) -> None:
        self._client = client
        self._table = table
        self._pk = f"breaker#{dependency}"

    async def __call__(self) -> bool:
        try:
            response = await asyncio.to_thread(
                self._client.get_item,
                TableName=self._table,
                Key={"pk": {"S": self._pk}},
                ConsistentRead=True,
            )
        except (BotoCoreError, ClientError) as exc:
            msg = f"the breaker override table is unavailable: {type(exc).__name__}"
            raise OverrideUnavailableError(msg) from exc
        item = response.get("Item")
        return item is not None and item.get("forced", {}).get("BOOL") is True
