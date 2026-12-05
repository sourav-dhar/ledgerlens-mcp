"""Pipeline stage 3: charge a verified caller's tokens, or answer ``429`` (ADR 0015).

It runs as ASGI middleware, after FastMCP has authenticated the request and before MCP
dispatch, so a refused call costs the gateway almost nothing. Only a verified identity is
charged: a request without one passes through untouched to be answered ``401``, so a
flood of anonymous or forged tokens can neither drain a victim's bucket nor fill the store.
The edge (API Gateway throttling) absorbs anonymous floods.

The request body is read to price the call: a ``tools/call`` costs its tool's weight, any
other request one token. The body is capped, because it is read before the call is allowed.
"""

import json
import math
import uuid
from typing import Any, cast

from mcp.server.auth.middleware.bearer_auth import AuthenticatedUser
from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from mcp_gateway.auth.principal import subject_of
from mcp_gateway.errors import ErrorBody, ErrorCode
from mcp_gateway.ratelimit import Decision, RateLimiter
from mcp_gateway.ratelimit.weights import DEFAULT_WEIGHT, TOOL_WEIGHTS

MAX_BODY_BYTES = 1024 * 1024
"""Bigger than any legitimate MCP request; refused with ``413`` before it is buffered."""


def weight_of(body: bytes) -> int:
    """Tokens a request costs: the sum over a batch, the tool's weight for a ``tools/call``."""
    try:
        parsed: Any = json.loads(body)
    except ValueError:
        return DEFAULT_WEIGHT
    messages = cast("list[object]", parsed) if isinstance(parsed, list) else [parsed]
    return sum(_weight_of_message(message) for message in messages) or DEFAULT_WEIGHT


def _weight_of_message(message: object) -> int:
    if not isinstance(message, dict):
        return DEFAULT_WEIGHT
    fields = cast("dict[str, object]", message)
    params = fields.get("params")
    if fields.get("method") != "tools/call" or not isinstance(params, dict):
        return DEFAULT_WEIGHT
    name = cast("dict[str, object]", params).get("name")
    return TOOL_WEIGHTS.get(name, DEFAULT_WEIGHT) if isinstance(name, str) else DEFAULT_WEIGHT


def _error(
    status: int,
    code: ErrorCode,
    message: str,
    *,
    retry_after_s: float | None = None,
    headers: dict[str, str] | None = None,
) -> JSONResponse:
    body = ErrorBody(
        code=code, message=message, trace_id=uuid.uuid4().hex, retry_after_s=retry_after_s
    )
    return JSONResponse(
        {"error": body.model_dump(mode="json", exclude_none=True)},
        status_code=status,
        headers=headers,
    )


class RateLimit:
    def __init__(self, app: ASGIApp, *, limiter: RateLimiter, mcp_path: str) -> None:
        self._app = app
        self._limiter = limiter
        self._path = mcp_path

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        user = scope.get("user")
        if (
            scope["type"] != "http"
            or scope["method"] != "POST"
            or scope["path"] != self._path
            or not isinstance(user, AuthenticatedUser)
        ):
            await self._app(scope, receive, send)
            return
        body = await _read_body(receive)
        if body is None:
            message = f"the request body is larger than {MAX_BODY_BYTES} bytes"
            response = _error(413, ErrorCode.INVALID_ARGUMENT, message)
            await response(scope, receive, send)
            return
        token = user.access_token
        decision = await self._limiter.take(
            client_id=token.client_id, sub=subject_of(token), weight=weight_of(body)
        )
        headers = self._headers(decision)
        if not decision.allowed:
            wait = max(1, math.ceil(decision.retry_after_s))
            message = f"rate limit exceeded; retry in {wait} s"
            response = _error(
                429,
                ErrorCode.RATE_LIMITED,
                message,
                retry_after_s=decision.retry_after_s,
                headers={"Retry-After": str(wait), **headers},
            )
            await response(scope, receive, send)
            return
        await self._app(scope, _replay(body, receive), _with_headers(send, headers))

    def _headers(self, decision: Decision) -> dict[str, str]:
        policy = self._limiter.policy
        return {
            "RateLimit-Policy": (
                f'"principal";q={policy.principal.per_minute};w=60, '
                f'"client";q={policy.client.per_minute};w=60'
            ),
            "RateLimit": (
                f'"{decision.bucket}";r={math.floor(decision.remaining)};'
                f"t={math.ceil(decision.reset_s)}"
            ),
        }


async def _read_body(receive: Receive) -> bytes | None:
    """The whole request body, or ``None`` if it is over the cap."""
    chunks: list[bytes] = []
    size = 0
    while True:
        message = await receive()
        if message["type"] != "http.request":
            return b"".join(chunks)
        chunk: bytes = message.get("body", b"")
        size += len(chunk)
        if size > MAX_BODY_BYTES:
            return None
        chunks.append(chunk)
        if not message.get("more_body", False):
            return b"".join(chunks)


def _replay(body: bytes, receive: Receive) -> Receive:
    """A ``receive`` that hands the app the body already read, then the real events."""
    delivered = False

    async def replay() -> Message:
        nonlocal delivered
        if not delivered:
            delivered = True
            return {"type": "http.request", "body": body, "more_body": False}
        return await receive()

    return replay


def _with_headers(send: Send, headers: dict[str, str]) -> Send:
    async def wrapped(message: Message) -> None:
        if message["type"] == "http.response.start":
            extra = [(k.lower().encode(), v.encode()) for k, v in headers.items()]
            message = {**message, "headers": [*message.get("headers", []), *extra]}
        await send(message)

    return wrapped
