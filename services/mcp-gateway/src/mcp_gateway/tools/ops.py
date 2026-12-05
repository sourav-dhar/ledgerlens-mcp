"""Operational tools: `get_service_health` (LLD §6)."""

from typing import Literal

from fastmcp import Context, FastMCP
from pydantic import BaseModel

from kosha_resilience import BreakerState
from mcp_gateway import SERVICE_NAME, __version__
from mcp_gateway.health import RateLimiterMode
from mcp_gateway.runtime import health
from mcp_gateway.tools.common import READ_ONLY


class DependencyHealth(BaseModel):
    """State of one downstream dependency as seen by this gateway instance."""

    name: str
    breaker_state: Literal["closed", "open", "half_open", "forced_open"]
    latency_ms: int | None
    """Median of this instance's latest successful calls; ``None`` before there is one."""


class ServiceHealth(BaseModel):
    """Gateway self-report returned by `get_service_health`."""

    status: Literal["ok", "degraded"]
    service: str
    version: str
    dependencies: list[DependencyHealth]
    rate_limiter: RateLimiterMode
    """``shared``: buckets live in DynamoDB. ``degraded``: they should, but the store is
    unusable and this instance limits by itself. ``per_instance``: no shared store configured."""


async def get_service_health(ctx: Context) -> ServiceHealth:
    """Report gateway status, each dependency's breaker state and latency, and rate limiting."""
    report = health(ctx)
    for dependency in report.dependencies.values():
        await dependency.breaker.refresh()  # cached: the flag shows even with no traffic
    return ServiceHealth(
        status="degraded" if report.degraded() else "ok",
        service=SERVICE_NAME,
        version=__version__,
        dependencies=[
            DependencyHealth(
                name=name,
                breaker_state=_state(dependency.breaker.state),
                latency_ms=dependency.latency_ms(),
            )
            for name, dependency in report.dependencies.items()
        ],
        rate_limiter=report.rate_limiter_mode(),
    )


def _state(state: BreakerState) -> Literal["closed", "open", "half_open", "forced_open"]:
    return state.value


def register(mcp: FastMCP) -> None:
    mcp.tool(get_service_health, title="Service health", annotations=READ_ONLY)
