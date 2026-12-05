"""What tools share within one gateway instance, and how a tool reaches it.

The server's lifespan opens one HTTP client per instance and builds the `Runtime` around it;
the `Authorize` middleware resolves the principal once per call. Tools read both through
the typed accessors here, so a missing piece is a clear error rather than a `KeyError`.
"""

import asyncio
import time
from collections.abc import AsyncGenerator, Awaitable, Callable, Collection
from contextlib import AbstractAsyncContextManager, asynccontextmanager
from dataclasses import dataclass
from typing import Any

import boto3
import httpx
from fastmcp import FastMCP
from fastmcp.server.context import Context
from pydantic import BaseModel

from mcp_gateway.auth.principal import Principal
from mcp_gateway.auth.scopes import Scope
from mcp_gateway.breaker_override import DynamoDbOverride
from mcp_gateway.chaos import ChaosTransport, Effects, Target
from mcp_gateway.clients.core_api import CORE_API, CoreApi
from mcp_gateway.clients.screening import SCREENING_SIM, OutboundLimiter, ScreeningVendor
from mcp_gateway.cursors import Cursors
from mcp_gateway.errors import DependencyUnavailableError, InternalError
from mcp_gateway.health import Dependency, InstanceHealth
from mcp_gateway.masking import mask, reveals_anything
from mcp_gateway.ratelimit.dynamodb import DYNAMODB_CONFIG
from mcp_gateway.resilience import core_api_policies, screening_policy
from mcp_gateway.settings import Settings, split_keys

RUNTIME = "runtime"
PRINCIPAL = "principal"
TRAIL = "audit_trail"


@dataclass(slots=True)
class Trail:
    """What a tool tells the audit record about its call, beyond what the call shows."""

    pii_unmasked: bool = False
    """The call returned a value that masking would have hidden."""


@dataclass(frozen=True, slots=True)
class Runtime:
    core_api: CoreApi | None
    """``None`` until an internal signing key is configured."""
    cursors: Cursors | None = None
    """``None`` until cursor keys are configured."""
    health: InstanceHealth | None = None
    """What `get_service_health` reports; filled in as the instance starts."""
    screening: ScreeningVendor | None = None
    """The screening vendor's client; ``None`` only in a hand-built runtime."""


def _dynamodb_override(settings: Settings, dependency: str) -> DynamoDbOverride | None:
    """The shared force-open flag of ``dependency``, when a table is configured; else none."""
    table = settings.breaker_override_table or settings.rate_limit_table
    if not table:
        return None
    client = boto3.client("dynamodb", config=DYNAMODB_CONFIG)  # pyright: ignore[reportUnknownMemberType]
    return DynamoDbOverride(client, table, dependency)


def _runtime(
    settings: Settings,
    http: httpx.AsyncClient,
    vendor_http: httpx.AsyncClient,
    health: InstanceHealth,
    *,
    override: Callable[[], Awaitable[bool]] | None,
    screening_override: Callable[[], Awaitable[bool]] | None,
    screening_sleep: Callable[[float], Awaitable[None]],
    screening_clock: Callable[[], float],
) -> Runtime:
    key, cursor_keys = settings.internal_signing_key, settings.cursor_keys
    policies = core_api_policies(
        settings, override=override or _dynamodb_override(settings, CORE_API)
    )
    client = (
        None
        if key is None
        else CoreApi(
            http,
            signing_key=key.get_secret_value().encode(),
            reads=policies.reads,
            writes=policies.writes,
        )
    )
    health.dependencies[CORE_API] = Dependency(
        breaker=policies.breaker,
        latency_ms=(lambda: None) if client is None else client.latency_ms,
    )
    screening = ScreeningVendor(
        vendor_http,
        policy=screening_policy(
            settings,
            sleep=screening_sleep,
            clock=screening_clock,
            override=screening_override or _dynamodb_override(settings, SCREENING_SIM),
        ),
        limiter=OutboundLimiter(
            settings.screening_rate_per_s, settings.screening_burst, clock=time.monotonic
        ),
        max_retry_after_s=settings.screening_breaker_open_for_s,
    )
    health.dependencies[SCREENING_SIM] = Dependency(
        breaker=screening.breaker, latency_ms=screening.latency_ms
    )
    return Runtime(
        core_api=client,
        screening=screening,
        cursors=None
        if cursor_keys is None
        else Cursors([k.encode() for k in split_keys(cursor_keys.get_secret_value())]),
        health=health,
    )


def lifespan(
    settings: Settings,
    health: InstanceHealth,
    *,
    transport: httpx.AsyncBaseTransport | None = None,
    breaker_override: Callable[[], Awaitable[bool]] | None = None,
    chaos_effects: Effects | None = None,
    screening_transport: httpx.AsyncBaseTransport | None = None,
    screening_breaker_override: Callable[[], Awaitable[bool]] | None = None,
    screening_sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
    screening_clock: Callable[[], float] = time.time,
) -> Callable[[FastMCP[Any]], AbstractAsyncContextManager[dict[str, Any]]]:
    """Open the instance's clients to core-api and the screening vendor while the server runs."""

    @asynccontextmanager
    async def run(_: FastMCP[Any]) -> AsyncGenerator[dict[str, Any]]:
        timeout = httpx.Timeout(
            settings.core_api_timeout_s, connect=settings.core_api_connect_timeout_s
        )
        vendor_timeout = httpx.Timeout(
            settings.screening_timeout_s, connect=settings.screening_connect_timeout_s
        )
        wire = transport
        vendor_wire = screening_transport
        if settings.chaos_enabled:
            wire = ChaosTransport(
                transport or httpx.AsyncHTTPTransport(),
                target=Target.CORE_API,
                effects=chaos_effects,
            )
            vendor_wire = ChaosTransport(
                screening_transport or httpx.AsyncHTTPTransport(),
                target=Target.SCREENING_SIM,
                effects=chaos_effects,
            )
        async with (
            httpx.AsyncClient(
                base_url=settings.core_api_url, transport=wire, timeout=timeout
            ) as http,
            httpx.AsyncClient(
                base_url=settings.screening_sim_url,
                transport=vendor_wire,
                timeout=vendor_timeout,
            ) as vendor_http,
        ):
            yield {
                RUNTIME: _runtime(
                    settings,
                    http,
                    vendor_http,
                    health,
                    override=breaker_override,
                    screening_override=screening_breaker_override,
                    screening_sleep=screening_sleep,
                    screening_clock=screening_clock,
                )
            }

    return run


def _the_runtime(ctx: Context) -> Runtime:
    runtime = ctx.lifespan_context.get(RUNTIME)
    if not isinstance(runtime, Runtime):
        msg = "the gateway's runtime was not started"
        raise InternalError(msg)
    return runtime


def health(ctx: Context) -> InstanceHealth:
    report = _the_runtime(ctx).health
    if report is None:
        msg = "the gateway's health report was not set up"
        raise InternalError(msg)
    return report


def core_api(ctx: Context) -> CoreApi:
    client = _the_runtime(ctx).core_api
    if client is None:
        msg = "core-api is not configured on this gateway"
        raise DependencyUnavailableError(msg, dependency=CORE_API)
    return client


def screening(ctx: Context) -> ScreeningVendor:
    client = _the_runtime(ctx).screening
    if client is None:
        msg = "the screening vendor is not configured on this gateway"
        raise DependencyUnavailableError(msg, dependency=SCREENING_SIM)
    return client


def cursors(ctx: Context) -> Cursors:
    found = _the_runtime(ctx).cursors
    if found is None:
        msg = "pagination is not configured on this gateway"
        raise InternalError(msg)
    return found


async def principal(ctx: Context) -> Principal:
    """The principal `Authorize` resolved for this call."""
    found = await ctx.get_state(PRINCIPAL)
    if not isinstance(found, Principal):
        msg = "no principal was resolved for this call"
        raise InternalError(msg)
    return found


async def note_pii_unmasked(ctx: Context) -> None:
    """Record, in this call's audit entry, that it returned personal data unmasked."""
    trail = await ctx.get_state(TRAIL)
    if isinstance(trail, Trail):
        trail.pii_unmasked = True


async def masked_view[M: BaseModel](ctx: Context, view: M, scopes: Collection[Scope]) -> M:
    """``view`` as a caller with ``scopes`` may see it.

    If that shows personal data a masked view would hide, the call's audit record says so
    (``pii_unmasked``). Every tool and resource masks through here, so the record cannot
    forget what a Role's scopes let it see.
    """
    if reveals_anything(view, scopes):
        await note_pii_unmasked(ctx)
    return mask(view, scopes)
