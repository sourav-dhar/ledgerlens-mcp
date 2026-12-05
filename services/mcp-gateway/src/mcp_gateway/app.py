"""ASGI application factory for Streamable HTTP."""

from fastmcp import FastMCP
from starlette.applications import Starlette
from starlette.middleware import Middleware

from mcp_gateway import health
from mcp_gateway.middleware.load_shed import LoadShed
from mcp_gateway.middleware.rate_limit import RateLimit
from mcp_gateway.ratelimit import RateLimiter, build_limiter
from mcp_gateway.server import create_server
from mcp_gateway.settings import Settings


def serve_http(
    server: FastMCP, settings: Settings, *, limiter: RateLimiter | None = None
) -> Starlette:
    """``server`` over stateless, JSON-response Streamable HTTP: safe behind Lambda and any
    load balancer, since no request depends on an earlier one reaching the same instance.

    An instance at ``max_in_flight`` sheds the next request before anything else; verified
    callers are then rate limited (``limiter``, built from ``settings`` unless a test supplies
    one) after FastMCP authenticates them and before the request is dispatched."""
    limiter = limiter or build_limiter(settings)
    health.of(server).rate_limiter = limiter
    limit = Middleware(RateLimit, limiter=limiter, mcp_path=settings.mcp_path)
    app = server.http_app(
        path=settings.mcp_path, stateless_http=True, json_response=True, middleware=[limit]
    )
    # Added last, so outermost: shedding comes before authentication costs anything.
    app.add_middleware(LoadShed, max_in_flight=settings.max_in_flight, mcp_path=settings.mcp_path)
    return app


def create_app(settings: Settings | None = None) -> Starlette:
    settings = settings or Settings()
    return serve_http(create_server(settings), settings)
