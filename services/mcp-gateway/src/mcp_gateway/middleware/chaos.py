"""Pipeline stage 5: arm the fault an operator's signed header asks for (resilience LLD §9)."""

import logging
import time
from collections.abc import Callable, Collection
from typing import override

from fastmcp.server.dependencies import get_http_headers
from fastmcp.server.middleware import CallNext, Middleware, MiddlewareContext
from fastmcp.tools.base import ToolResult
from mcp import types as mt

from mcp_gateway import chaos
from mcp_gateway.auth.principal import Principal
from mcp_gateway.runtime import PRINCIPAL

logger = logging.getLogger(__name__)


class ChaosStage(Middleware):
    def __init__(
        self,
        *,
        key: bytes | None,
        operators: Collection[str],
        clock: Callable[[], float] = time.time,
    ) -> None:
        self._key = key
        self._operators = frozenset(operators)
        self._clock = clock

    async def _armed(
        self, context: MiddlewareContext[mt.CallToolRequestParams], value: str
    ) -> chaos.ArmedFault | None:
        """The fault ``value`` arms, or ``None`` (and a warning saying why) if it is ignored."""
        ctx = context.fastmcp_context
        principal = None if ctx is None else await ctx.get_state(PRINCIPAL)
        client_id = principal.client_id if isinstance(principal, Principal) else None
        outcome: chaos.ArmedFault | chaos.Refusal
        if self._key is None:
            outcome = chaos.Refusal.NO_KEY
        elif client_id not in self._operators:
            outcome = chaos.Refusal.NOT_OPERATOR
        else:
            outcome = chaos.parse(value, self._key, now=self._clock())
        if isinstance(outcome, chaos.Refusal):
            logger.warning(
                "chaos header ignored: reason=%s client_id=%s tool=%s",
                outcome.value,
                client_id,
                context.message.name,
            )
            return None
        return outcome

    @override
    async def on_call_tool(
        self,
        context: MiddlewareContext[mt.CallToolRequestParams],
        call_next: CallNext[mt.CallToolRequestParams, ToolResult],
    ) -> ToolResult:
        value = get_http_headers().get(chaos.HEADER.lower())
        armed = None if value is None else await self._armed(context, value)
        token = chaos.ARMED.set(armed)
        try:
            return await call_next(context)
        finally:
            chaos.ARMED.reset(token)
