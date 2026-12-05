"""Pipeline stage 9: one audit record per tool call, success or failure (LLD §2).

It wraps `Authorize`, so a call refused for its identity or its scope is recorded as denied,
and it sits inside `ErrorResults`, so it sees the failure before it becomes a result. The
write is made after the tool has finished and is bounded by ``audit_timeout_s``; whatever
goes wrong with it is logged and never reaches the caller, because an outage of the audit
log must not become an outage of every tool (security LLD §5).

``audit_id`` is minted once per call: the client may retry the write, and core-api stores the
first record under that ID, so a retry cannot record the call twice.
"""

import asyncio
import logging
import time
from collections.abc import Mapping
from typing import Any, override
from urllib.parse import urlsplit

from fastmcp.resources.base import ResourceResult
from fastmcp.server.context import Context
from fastmcp.server.middleware import CallNext, Middleware, MiddlewareContext
from fastmcp.tools.base import ToolResult
from mcp import types as mt

from kosha_domain.ids import IdPrefix, new_id
from kosha_domain.signing import Principal as SignedPrincipal
from mcp_gateway.audit import (
    UNASSIGNED,
    AuditReceipt,
    AuditRecord,
    args_hash,
    outcome_of,
    resource_ids,
)
from mcp_gateway.auth.principal import Principal, subject_of
from mcp_gateway.auth.scopes import Role
from mcp_gateway.errors import TRACE_ID, ErrorCode, code_of
from mcp_gateway.middleware.authorize import TokenSource
from mcp_gateway.runtime import PRINCIPAL, TRAIL, Trail, core_api

logger = logging.getLogger(__name__)


class Audit(Middleware):
    def __init__(
        self, *, timeout_s: float, token_source: TokenSource, machine_roles: Mapping[str, Role]
    ) -> None:
        self._timeout_s = timeout_s
        self._token_source = token_source
        self._machine_roles = machine_roles

    @override
    async def on_call_tool(
        self,
        context: MiddlewareContext[mt.CallToolRequestParams],
        call_next: CallNext[mt.CallToolRequestParams, ToolResult],
    ) -> ToolResult:
        return await self._audited(
            context, call_next, name=context.message.name, arguments=context.message.arguments
        )

    @override
    async def on_read_resource(
        self,
        context: MiddlewareContext[mt.ReadResourceRequestParams],
        call_next: CallNext[mt.ReadResourceRequestParams, ResourceResult],
    ) -> ResourceResult:
        uri = str(context.message.uri)
        return await self._audited(
            context, call_next, name=f"resource:{urlsplit(uri).scheme}", arguments={"uri": uri}
        )

    async def _audited[P, R](
        self,
        context: MiddlewareContext[P],
        call_next: CallNext[P, R],
        *,
        name: str,
        arguments: dict[str, Any] | None,
    ) -> R:
        ctx = context.fastmcp_context
        started = time.monotonic()
        trail = Trail()
        if ctx is not None:
            await ctx.set_state(TRAIL, trail, serializable=False)
        code: ErrorCode | None = None
        try:
            return await call_next(context)
        except Exception as exc:
            code = code_of(exc)
            raise
        finally:
            if ctx is not None:
                await self._write(ctx, name, arguments, trail, code=code, started=started)

    async def _write(
        self,
        ctx: Context,
        name: str,
        arguments: dict[str, Any] | None,
        trail: Trail,
        *,
        code: ErrorCode | None,
        started: float,
    ) -> None:
        try:
            who = await self._who(ctx)
            if who is None:
                logger.warning("no verified identity to record the call to %s for", name)
                return
            actor, client_id, roles = who
            record = AuditRecord(
                audit_id=new_id(IdPrefix.AUDIT_RECORD),
                client_id=client_id,
                roles=roles,
                tool_name=name,
                args_hash=args_hash(arguments),
                resource_ids=resource_ids(arguments),
                pii_unmasked=trail.pii_unmasked,
                outcome=outcome_of(code),
                error_code=code.value if code else None,
                latency_ms=round((time.monotonic() - started) * 1000),
                trace_id=await ctx.get_state(TRACE_ID),
            )
            async with asyncio.timeout(self._timeout_s):
                await core_api(ctx).post(
                    SignedPrincipal(actor, None), "/v1/audit", record, AuditReceipt
                )
        except Exception:
            logger.exception("audit write failed for the call to %s", name)

    async def _who(self, ctx: Context) -> tuple[str, str, list[str]] | None:
        """Actor, client and Roles of the caller: the principal `Authorize` resolved, or, for
        a verified caller it refused before that, what the token itself says."""
        principal = await ctx.get_state(PRINCIPAL)
        if isinstance(principal, Principal):
            return principal.sub, principal.client_id, [principal.role.value]
        token = self._token_source()
        if token is None:
            return None
        return subject_of(token), token.client_id, [UNASSIGNED]
