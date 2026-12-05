"""Build the limiter a deployment runs from its settings."""

import time

import boto3

from mcp_gateway.ratelimit.buckets import BucketStore, InMemoryStore, Limit, Policy
from mcp_gateway.ratelimit.dynamodb import DYNAMODB_CONFIG, DynamoDbStore
from mcp_gateway.ratelimit.limiter import RateLimiter
from mcp_gateway.settings import Settings


def build_limiter(settings: Settings) -> RateLimiter:
    policy = Policy(
        principal=Limit(settings.principal_per_minute, settings.principal_burst),
        client=Limit(settings.client_per_minute, settings.client_burst),
    )
    store: BucketStore = InMemoryStore()
    if settings.rate_limit_table:
        client = boto3.client("dynamodb", config=DYNAMODB_CONFIG)  # pyright: ignore[reportUnknownMemberType]
        store = DynamoDbStore(client, settings.rate_limit_table)
    return RateLimiter(store, policy, clock=time.time)
