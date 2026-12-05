"""Build the limiter a deployment runs from its settings."""

import time

from mcp_gateway.ratelimit.buckets import InMemoryStore, Limit, Policy
from mcp_gateway.ratelimit.limiter import RateLimiter
from mcp_gateway.settings import Settings


def build_limiter(settings: Settings) -> RateLimiter:
    policy = Policy(
        principal=Limit(settings.principal_per_minute, settings.principal_burst),
        client=Limit(settings.client_per_minute, settings.client_burst),
    )
    return RateLimiter(InMemoryStore(), policy, clock=time.time)
