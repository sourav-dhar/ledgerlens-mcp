"""Pipeline stage 4: who is calling, and may they use this tool or resource (LLD §2, ADR 0016).

The principal is resolved once per call from the verified access token and kept in the
call's state for the tool. The scope comes from one table, `TOOL_SCOPES` (or
`RESOURCE_SCOPES` for a resource, by URI scheme), and a tool or resource missing from its
table is refused: forgetting to declare a scope fails closed. A prompt holds no data, so it
needs only a verified caller with a Role.
"""

from collections.abc import Callable, Mapping
from typing import Any, override
from urllib.parse import urlsplit

from fastmcp.prompts.base import PromptResult
from fastmcp.server.auth import AccessToken
from fastmcp.server.middleware import CallNext, Middleware, MiddlewareContext
from fastmcp.tools.base import ToolResult
from mcp import types as mt

from mcp_gateway.auth.principal import Principal, principal_from
from mcp_gateway.auth.scopes import RESOURCE_SCOPES, TOOL_SCOPES, Role
from mcp_gateway.errors import ForbiddenError, InternalError, UnauthenticatedError
from mcp_gateway.runtime import PRINCIPAL

type TokenSource = Callable[[], AccessToken | None]


class Authorize(Middleware):
    def __init__(self, *, machine_roles: Mapping[str, Role], token_source: TokenSource) -> None:
        self._machine_roles = machine_roles
        self._token_source = token_source

    async def _resolve(self, context: MiddlewareContext[Any]) -> Principal:
        """The verified caller, kept in the call's state for the tool and the audit."""
        token = self._token_source()
        if token is None:
            msg = "the call carries no verified identity"
            raise UnauthenticatedError(msg)
        principal = principal_from(token, machine_roles=self._machine_roles)
        if context.fastmcp_context is None:  # pragma: no cover — FastMCP always sets it
            msg = "a request arrived without a request context"
            raise InternalError(msg)
        # Before any scope check, so a call refused for its scope is still audited as theirs.
        await context.fastmcp_context.set_state(PRINCIPAL, principal, serializable=False)
        return principal

    @override
    async def on_call_tool(
        self,
        context: MiddlewareContext[mt.CallToolRequestParams],
        call_next: CallNext[mt.CallToolRequestParams, ToolResult],
    ) -> ToolResult:
        principal = await self._resolve(context)
        scope = TOOL_SCOPES.get(context.message.name)
        if scope is None:
            msg = f"the tool {context.message.name!r} is not available"
            raise ForbiddenError(msg)
        principal.require(scope)
        return await call_next(context)

    @override
    async def check_resource_access(
        self, context: MiddlewareContext[mt.ReadResourceRequestParams]
    ) -> None:
        principal = await self._resolve(context)
        scheme = urlsplit(str(context.message.uri)).scheme
        scope = RESOURCE_SCOPES.get(scheme)
        if scope is None:
            msg = f"resources of the kind {scheme!r} are not available"
            raise ForbiddenError(msg)
        principal.require(scope)

    @override
    async def on_get_prompt(
        self,
        context: MiddlewareContext[mt.GetPromptRequestParams],
        call_next: CallNext[mt.GetPromptRequestParams, PromptResult],
    ) -> PromptResult:
        await self._resolve(context)
        return await call_next(context)
