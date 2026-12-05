"""Serve the gateway over its real HTTP transport, with identity configured.

Tests that go over HTTP (authentication, rate limiting) share this: the gateway is built the
way a deployment builds it, bearer tokens are verified against a `FakeIdentityProvider`, and
core-api is an in-process fake. A test sends a bearer token and reads an HTTP status or a
tool result.
"""

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from typing import Any

import httpx
from gateway_harness import FakeCoreApi, no_sleep
from httpx import ASGITransport, AsyncClient, Response
from identity_provider import AUDIENCE, ISSUER, JWKS_URI, PUBLIC_URL, FakeIdentityProvider
from signed import TEST_KEY

from mcp_gateway.app import serve_http
from mcp_gateway.chaos import Effects
from mcp_gateway.ratelimit import RateLimiter
from mcp_gateway.server import create_server
from mcp_gateway.settings import Settings

ACCEPT_BOTH = {"Accept": "application/json, text/event-stream"}
AUTH = {
    "jwt_issuer": ISSUER,
    "jwt_jwks_uri": JWKS_URI,
    "public_url": PUBLIC_URL,
    "jwt_audience": AUDIENCE,
}


def settings_with_identity(**overrides: Any) -> Settings:
    return Settings.model_validate(
        {
            "core_api_retry_base_s": 0,
            "screening_retry_base_s": 0,
            "internal_signing_key": TEST_KEY,
            **AUTH,
            **overrides,
        }
    )


@asynccontextmanager
async def serve(
    idp: FakeIdentityProvider,
    *,
    limiter: RateLimiter | None = None,
    core_api: FakeCoreApi | None = None,
    chaos_effects: Effects | None = None,
    screening: httpx.AsyncBaseTransport | None = None,
    **overrides: Any,
) -> AsyncGenerator[AsyncClient]:
    settings = settings_with_identity(**overrides)
    server = create_server(
        settings,
        core_api_transport=core_api or FakeCoreApi(),
        screening_transport=screening,
        screening_sleep=no_sleep,
        jwks_client=idp.client(),
        chaos_effects=chaos_effects,
    )
    app = serve_http(server, settings, limiter=limiter)
    async with (
        app.router.lifespan_context(app),
        AsyncClient(transport=ASGITransport(app=app), base_url=PUBLIC_URL) as http,
    ):
        yield http


async def rpc(
    http: AsyncClient,
    body: dict[str, Any],
    token: str | None,
    headers: dict[str, str] | None = None,
) -> Response:
    headers = {**ACCEPT_BOTH, **(headers or {})}
    if token is not None:
        headers["Authorization"] = f"Bearer {token}"
    return await http.post("/mcp", headers=headers, json=body)


async def call(
    http: AsyncClient,
    tool: str,
    arguments: dict[str, Any],
    token: str | None,
    headers: dict[str, str] | None = None,
) -> Response:
    body = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {"name": tool, "arguments": arguments},
    }
    return await rpc(http, body, token, headers)


async def health(http: AsyncClient, token: str | None) -> Response:
    return await call(http, "get_service_health", {}, token)
