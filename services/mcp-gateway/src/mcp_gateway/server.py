"""MCP server definition: the pipeline, and every tool, resource and prompt."""

import asyncio
import time
from collections.abc import Awaitable, Callable

import httpx
import httpx2
from fastmcp import FastMCP
from fastmcp.server.dependencies import get_access_token
from starlette.requests import Request
from starlette.responses import JSONResponse

from mcp_gateway import SERVICE_NAME, __version__, health, prompts, resources
from mcp_gateway.auth.provider import build_auth
from mcp_gateway.chaos import Effects
from mcp_gateway.errors import ErrorResults
from mcp_gateway.middleware.audit import Audit
from mcp_gateway.middleware.authorize import Authorize, TokenSource
from mcp_gateway.middleware.chaos import ChaosStage
from mcp_gateway.middleware.deadline import DeadlineStage
from mcp_gateway.runtime import lifespan
from mcp_gateway.settings import Settings, split_keys
from mcp_gateway.tools import customers, knowledge, kyc, ops, payments, risk, writes

INSTRUCTIONS = """\
LedgerLens gives Kosha Financial staff read access to customers, accounts,
transactions, KYC and AML data, controlled write actions for disputes and
transaction reviews, and search over internal policies and SOPs.
All data is synthetic. Personal data is masked unless the caller holds kyc:pii.
"""


def _probe_body() -> dict[str, str]:
    return {"status": "ok", "service": SERVICE_NAME, "version": __version__}


async def _healthz(_: Request) -> JSONResponse:
    """Liveness: the process is up and serving requests."""
    return JSONResponse(_probe_body())


async def _readyz(_: Request) -> JSONResponse:
    """Readiness: dependency checks are added as dependencies arrive."""
    return JSONResponse(_probe_body())


def create_server(
    settings: Settings | None = None,
    *,
    core_api_transport: httpx.AsyncBaseTransport | None = None,
    token_source: TokenSource = get_access_token,
    jwks_client: httpx2.AsyncClient | None = None,
    breaker_override: Callable[[], Awaitable[bool]] | None = None,
    chaos_effects: Effects | None = None,
    screening_transport: httpx.AsyncBaseTransport | None = None,
    screening_breaker_override: Callable[[], Awaitable[bool]] | None = None,
    screening_sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
    screening_clock: Callable[[], float] = time.time,
) -> FastMCP:
    """Build the MCP server with every tool registered.

    ``core_api_transport``, ``screening_transport``, ``token_source`` and ``jwks_client`` exist
    for tests: the first two route calls to an in-process core-api and screening vendor (or
    wrap the real ones, as the chaos stage does), the third supplies the identity JWT
    verification would, and the fourth fetches the identity provider's key set.
    ``chaos_effects`` replaces what an injected fault sleeps and rolls with, so a test neither
    waits nor gambles. ``breaker_override`` and ``screening_breaker_override`` stand in for the
    operator's force-open flags, and ``screening_sleep`` and ``screening_clock`` for the pause
    between the vendor's attempts and the time its breaker reads.
    """
    settings = settings or Settings()
    instance_health = health.InstanceHealth(rate_limits_shared=bool(settings.rate_limit_table))
    mcp = FastMCP(
        name="LedgerLens",
        instructions=INSTRUCTIONS,
        auth=build_auth(settings, jwks_client),
        version=__version__,
        lifespan=lifespan(
            settings,
            instance_health,
            transport=core_api_transport,
            breaker_override=breaker_override,
            chaos_effects=chaos_effects,
            screening_transport=screening_transport,
            screening_breaker_override=screening_breaker_override,
            screening_sleep=screening_sleep,
            screening_clock=screening_clock,
        ),
        mask_error_details=True,
        strict_input_validation=True,
    )
    # Outermost first: every failure below, authorization included, becomes a result, and the
    # audit sees each one first, before it is turned into one.
    health.attach(mcp, instance_health)
    mcp.add_middleware(ErrorResults())
    mcp.add_middleware(
        Audit(
            timeout_s=settings.audit_timeout_s,
            token_source=token_source,
            machine_roles=settings.machine_client_roles,
        )
    )
    mcp.add_middleware(
        Authorize(machine_roles=settings.machine_client_roles, token_source=token_source)
    )
    if settings.chaos_enabled:
        key = settings.chaos_key
        mcp.add_middleware(
            ChaosStage(
                key=None if key is None else key.get_secret_value().encode(),
                operators=split_keys(settings.chaos_operator_clients),
            )
        )
    mcp.add_middleware(DeadlineStage())
    ops.register(mcp)
    customers.register(mcp)
    resources.register(mcp)
    prompts.register(mcp)
    kyc.register(mcp)
    payments.register(mcp)
    risk.register(mcp)
    knowledge.register(mcp)
    writes.register(mcp)
    mcp.custom_route("/healthz", methods=["GET"], include_in_schema=False)(_healthz)
    mcp.custom_route("/readyz", methods=["GET"], include_in_schema=False)(_readyz)
    return mcp
