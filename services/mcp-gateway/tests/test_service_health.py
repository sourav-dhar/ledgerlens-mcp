"""`get_service_health` reports what this instance knows about its dependencies (LLD §6)."""

import asyncio
import time
from typing import Any

import httpx
import pytest
from fake_screening import FakeScreeningSim, unavailable
from fastmcp import Client
from gateway_harness import SETTINGS, FakeCoreApi, access_token, core_api_error, gateway
from gateway_http import call, serve
from identity_provider import FakeIdentityProvider

from kosha_domain.ids import IdPrefix, new_id
from mcp_gateway.ratelimit import (
    BucketState,
    BucketStore,
    InMemoryStore,
    Limit,
    Policy,
    RateLimiter,
    StoreUnavailableError,
)
from mcp_gateway.server import create_server

pytestmark = pytest.mark.anyio

CUSTOMER_ID = new_id(IdPrefix.CUSTOMER)


async def _health(client: Client[Any]) -> dict[str, Any]:
    result = await client.call_tool("get_service_health", {})
    assert result.structured_content is not None
    return result.structured_content


async def test_a_fresh_instance_reports_both_dependencies_closed_and_with_no_latency_yet() -> None:
    async with Client(gateway(FakeCoreApi(), access_token())) as client:
        health = await _health(client)

    assert health["status"] == "ok"
    assert health["dependencies"] == [
        {"name": "core-api", "breaker_state": "closed", "latency_ms": None},
        {"name": "screening-sim", "breaker_state": "closed", "latency_ms": None},
    ]


async def test_an_open_breaker_makes_the_gateway_degraded() -> None:
    core = FakeCoreApi({f"GET /v1/customers/{CUSTOMER_ID}": core_api_error(503, "unavailable")})
    settings = SETTINGS.model_copy(update={"core_api_breaker_window": 2})
    async with Client(gateway(core, access_token(), settings=settings)) as client:
        for _ in range(2):
            failed = await client.call_tool(
                "get_customer_profile", {"customer_id": CUSTOMER_ID}, raise_on_error=False
            )
            assert failed.is_error
        health = await _health(client)

    assert health["status"] == "degraded"
    core_api, vendor = health["dependencies"]
    assert (core_api["name"], core_api["breaker_state"]) == ("core-api", "open")
    assert vendor["breaker_state"] == "closed"  # each dependency has its own breaker


async def test_latency_appears_once_core_api_has_answered() -> None:
    core = FakeCoreApi({"GET /v1/customers": httpx.Response(200, json={"customers": []})})
    async with Client(gateway(core, access_token())) as client:
        found = await client.call_tool("search_customers", {"name": "Ravi"}, raise_on_error=False)
        assert not found.is_error, found.content
        health = await _health(client)

    core_api, vendor = health["dependencies"]
    assert isinstance(core_api["latency_ms"], int)
    assert core_api["latency_ms"] >= 0
    assert vendor["latency_ms"] is None  # nothing has asked the vendor yet


async def test_the_vendor_breaker_opening_makes_the_gateway_degraded_and_is_listed() -> None:
    settings = SETTINGS.model_copy(update={"screening_breaker_window": 2})
    vendor = FakeScreeningSim(unavailable())
    server = gateway(FakeCoreApi(), access_token(), settings=settings, screening_transport=vendor)
    async with Client(server) as client:
        for _ in range(2):
            await client.call_tool("screen_entity", {"name": "Ravi Kumar"})
        health = await _health(client)

    assert health["status"] == "degraded"
    core_api, screening = health["dependencies"]
    assert core_api["breaker_state"] == "closed"
    assert (screening["name"], screening["breaker_state"]) == ("screening-sim", "open")


async def test_vendor_latency_appears_once_the_vendor_has_answered() -> None:
    server = gateway(FakeCoreApi(), access_token(), screening_transport=FakeScreeningSim())
    async with Client(server) as client:
        await client.call_tool("screen_entity", {"name": "Ravi Kumar"})
        health = await _health(client)

    assert isinstance(health["dependencies"][1]["latency_ms"], int)


class DownStore(InMemoryStore):
    """A shared store that cannot be reached."""

    async def get(self, key: str) -> BucketState | None:  # noqa: ARG002 (the store's own signature)
        msg = "the store is down"
        raise StoreUnavailableError(msg)


async def _rate_limiter_seen_over_http(
    store: BucketStore, rate_limit_table: str | None = None
) -> tuple[str, str]:
    idp = FakeIdentityProvider()
    limiter = RateLimiter(
        store, Policy(principal=Limit(60, 20), client=Limit(300, 100)), clock=time.time
    )
    async with serve(idp, limiter=limiter, rate_limit_table=rate_limit_table) as http:
        response = await call(http, "get_service_health", {}, idp.token())
    health = response.json()["result"]["structuredContent"]
    return health["rate_limiter"], health["status"]


async def test_a_shared_store_that_is_down_is_reported_not_just_logged(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("AWS_DEFAULT_REGION", "eu-north-1")  # a table means a boto3 client
    mode, status = await _rate_limiter_seen_over_http(DownStore(), rate_limit_table="kosha-rl")

    assert (mode, status) == ("degraded", "degraded")


async def test_a_healthy_shared_store_is_reported_as_shared(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("AWS_DEFAULT_REGION", "eu-north-1")  # a table means a boto3 client
    mode, status = await _rate_limiter_seen_over_http(InMemoryStore(), rate_limit_table="kosha-rl")

    assert (mode, status) == ("shared", "ok")


async def test_no_shared_store_by_design_is_per_instance_and_not_a_fault() -> None:
    mode, status = await _rate_limiter_seen_over_http(InMemoryStore())

    assert (mode, status) == ("per_instance", "ok")


class Operator:
    """The force-open flag an operator sets in the shared table, in memory."""

    def __init__(self) -> None:
        self.forced = False

    async def __call__(self) -> bool:
        return self.forced


async def test_an_operator_forcing_core_api_open_shows_in_health_and_stops_calls() -> None:
    operator = Operator()
    core = FakeCoreApi()
    settings = SETTINGS.model_copy(update={"breaker_override_ttl_s": 0.001})
    server = create_server(
        settings,
        core_api_transport=core,
        token_source=access_token,
        breaker_override=operator,
    )
    async with Client(server) as client:
        assert (await _health(client))["dependencies"][0]["breaker_state"] == "closed"

        operator.forced = True
        await asyncio.sleep(0.01)
        health = await _health(client)  # no core-api traffic: the report itself refreshes it
        assert (health["status"], health["dependencies"][0]["breaker_state"]) == (
            "degraded",
            "forced_open",
        )

        refused = await client.call_tool(
            "get_customer_profile", {"customer_id": CUSTOMER_ID}, raise_on_error=False
        )
        assert refused.structured_content is not None
        assert refused.structured_content["error"]["code"] == "dependency_unavailable"
        assert core.requests == []

        operator.forced = False
        await asyncio.sleep(0.01)
        assert (await _health(client))["dependencies"][0]["breaker_state"] == "closed"
