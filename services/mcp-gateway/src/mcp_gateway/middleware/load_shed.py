"""Pipeline stage 1: refuse work an instance has no room for (resilience LLD §7).

An instance already answering ``max_in_flight`` MCP requests answers the next with ``503``
and ``Retry-After`` instead of queueing it: a queued request waits past the point its caller
would give up, and the work it finally does is wasted. It is the outermost stage, ahead of
authentication, so a request that will be refused costs no signature verification.

Only the MCP endpoint is counted. Probes are never shed, because the platform decides
whether to keep an instance by asking them, and a busy instance is not a dead one.

Not here yet: refusing a request whose remaining budget is already too small, which needs
the deadline stage (P4, `kosha-resilience`).
"""

import logging

from starlette.types import ASGIApp, Receive, Scope, Send

from mcp_gateway.errors import ErrorCode
from mcp_gateway.http_errors import error_response

logger = logging.getLogger(__name__)

RETRY_AFTER_S = 1
"""A shed request may be retried at once elsewhere or very soon here: load clears fast."""


class LoadShed:
    def __init__(self, app: ASGIApp, *, max_in_flight: int, mcp_path: str) -> None:
        self._app = app
        self._max = max_in_flight
        self._path = mcp_path
        self.in_flight = 0
        self.shed = 0
        """Requests refused so far, for tests and the instance's own health report."""
        self._shedding = False

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http" or scope["path"] != self._path:
            await self._app(scope, receive, send)
            return
        if self.in_flight >= self._max:
            self.shed += 1
            if not self._shedding:
                logger.warning("shedding load: %d requests in flight", self.in_flight)
                self._shedding = True
            response = error_response(
                503,
                ErrorCode.OVERLOADED,
                "this instance is at capacity; retry shortly",
                retry_after_s=RETRY_AFTER_S,
                headers={"Retry-After": str(RETRY_AFTER_S)},
            )
            await response(scope, receive, send)
            return
        self._shedding = False
        self.in_flight += 1
        try:
            await self._app(scope, receive, send)
        finally:
            self.in_flight -= 1
