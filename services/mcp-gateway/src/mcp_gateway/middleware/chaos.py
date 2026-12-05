"""Pipeline stage 5: arm the fault an operator's signed header asks for (resilience LLD §9)."""

import logging
import time
from collections.abc import Callable, Collection
from typing import override

from fastmcp.server.dependencies import get_http_headers
from fastmcp.server.middleware import CallNext, Middleware, MiddlewareContext
from fastmcp.tools.base import ToolResult
from mcp import types as mt

from kosha_domain.signing import MIN_KEY_BYTES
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
        if key is not None and len(key) < MIN_KEY_BYTES:
            msg = f"a chaos key must be at least {MIN_KEY_BYTES} bytes"
            raise ValueError(msg)
        self._key = key
        self._operators = frozenset(operators)
        self._clock = clock

    async def _armed(
        self, context: MiddlewareContext[mt.CallToolRequestParams], value: str
    ) -> chaos.ArmedFault | None:
        """The fault ``value`` arms, or ``None`` (and a warning saying why) if it is ignored."""
        ctx = context.fastmcp_context
        principal = None if ctx is None else await ctx.get_state(PRINCIPAL)
        who = principal if isinstance(principal, Principal) else None
        tool = context.message.name
        outcome: chaos.ArmedFault | chaos.Refusal
        failure = ""
        if self._key is None:
            outcome = chaos.Refusal.NO_KEY
        elif who is None or who.client_id not in self._operators:
            outcome = chaos.Refusal.NOT_OPERATOR
        elif who.sub != who.client_id:  # a person signed in through that client
            outcome = chaos.Refusal.NOT_MACHINE_CLIENT
        else:
            try:
                outcome = chaos.parse(value, self._key, now=self._clock(), client_id=who.client_id)
            except Exception as exc:  # a chaos header must never be able to fail a call
                outcome = chaos.Refusal.MALFORMED
                failure = f" error={type(exc).__name__}"  # never the message: it may echo fields
        client_id, sub = (None, None) if who is None else (who.client_id, who.sub)
        if isinstance(outcome, chaos.Refusal):
            logger.warning(
                "chaos header ignored: reason=%s client_id=%s sub=%s tool=%s%s",
                outcome.value,
                client_id,
                sub,
                tool,
                failure,
            )
            return None
        logger.warning(
            "chaos fault armed: client_id=%s sub=%s tool=%s target=%s fault=%s ms=%d p=%s exp=%d",
            client_id,
            sub,
            tool,
            outcome.target.value,
            outcome.fault.value,
            outcome.ms,
            outcome.p,
            outcome.expires,
        )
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
