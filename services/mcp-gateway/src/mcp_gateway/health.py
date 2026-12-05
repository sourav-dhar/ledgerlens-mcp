"""What one gateway instance knows about itself and its dependencies (resilience LLD §10).

`get_service_health` reads it. It is built with the server and completed as the pieces come
up: the runtime registers each dependency when the instance starts, and `serve_http` adds the
rate limiter it builds for the app.
"""

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Literal

from fastmcp import FastMCP

from kosha_resilience import BreakerState, CircuitBreaker

if TYPE_CHECKING:
    from mcp_gateway.ratelimit import RateLimiter

type RateLimiterMode = Literal["shared", "degraded", "per_instance", "off"]

_ATTRIBUTE = "kosha_instance_health"


@dataclass(frozen=True, slots=True)
class Dependency:
    breaker: CircuitBreaker
    latency_ms: Callable[[], int | None]
    """Median of the latest successful attempts, or ``None`` before there is one."""


@dataclass(slots=True)
class InstanceHealth:
    rate_limits_shared: bool
    """Whether the limiter was configured with a shared store (``RATE_LIMIT_TABLE``)."""
    dependencies: dict[str, Dependency] = field(default_factory=dict[str, Dependency])
    rate_limiter: "RateLimiter | None" = None

    def rate_limiter_mode(self) -> RateLimiterMode:
        """``degraded`` is the one to alarm on: the shared store is configured but unusable."""
        if self.rate_limiter is None:
            return "off"
        if not self.rate_limits_shared:
            return "per_instance"
        return "degraded" if self.rate_limiter.degraded else "shared"

    def degraded(self) -> bool:
        return self.rate_limiter_mode() == "degraded" or any(
            dependency.breaker.state is not BreakerState.CLOSED
            for dependency in self.dependencies.values()
        )


def attach(server: FastMCP, health: InstanceHealth) -> None:
    setattr(server, _ATTRIBUTE, health)


def of(server: FastMCP) -> InstanceHealth:
    health = getattr(server, _ATTRIBUTE, None)
    if not isinstance(health, InstanceHealth):
        msg = "this server was not built by create_server"
        raise TypeError(msg)
    return health
