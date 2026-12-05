"""Pipeline stage 6: start the call's budget and hold it for everything beneath (LLD §2)."""

import time
from collections.abc import Callable
from typing import override

from fastmcp.server.dependencies import get_http_headers
from fastmcp.server.middleware import CallNext, Middleware, MiddlewareContext
from fastmcp.tools.base import ToolResult
from mcp import types as mt

from kosha_resilience import Deadline
from mcp_gateway import deadline as budget
from mcp_gateway.errors import DeadlineExceededError

_MAX_HINT_DIGITS = 9  # a billion milliseconds is eleven days: no honest client sends more


def _client_timeout_s() -> float | None:
    """The client's own timeout from its header, or ``None`` when absent or unusable."""
    value = get_http_headers().get(budget.CLIENT_TIMEOUT_HEADER.lower())
    if (
        value is None
        or not (value.isascii() and value.isdecimal())
        or len(value) > _MAX_HINT_DIGITS
    ):
        return None
    millis = int(value)
    return millis / 1000 if millis > 0 else None


class DeadlineStage(Middleware):
    def __init__(self, *, clock: Callable[[], float] = time.time) -> None:
        self._clock = clock

    @override
    async def on_call_tool(
        self,
        context: MiddlewareContext[mt.CallToolRequestParams],
        call_next: CallNext[mt.CallToolRequestParams, ToolResult],
    ) -> ToolResult:
        seconds = budget.TOOL_BUDGET_S.get(context.message.name, budget.DEFAULT_BUDGET_S)
        hint_s = _client_timeout_s()
        if hint_s is not None:
            seconds = min(seconds, hint_s)
        if seconds < budget.MIN_BUDGET_S:
            msg = "the time allowed for this call is too short to start it"
            raise DeadlineExceededError(msg)
        token = budget.CURRENT.set(Deadline.after(seconds, clock=self._clock))
        try:
            return await call_next(context)
        finally:
            budget.CURRENT.reset(token)
