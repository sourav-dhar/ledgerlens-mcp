"""Rate limiting over the deployed transport (ADR 0015, resilience LLD §6, pipeline stage 3).

A call over its limit is answered `429` before MCP dispatch, with when to come back in
headers and in the body. Only a verified identity is charged: anonymous floods are the edge
layers' job and are answered `401` without touching a bucket.
"""

import pytest
from gateway_http import call, health, rpc, serve
from httpx import AsyncClient, Response
from identity_provider import FakeIdentityProvider

from mcp_gateway.ratelimit import InMemoryStore, Limit, Policy, RateLimiter

pytestmark = pytest.mark.anyio

POLICY = Policy(principal=Limit(per_minute=60, burst=20), client=Limit(per_minute=300, burst=100))
NOW = 1_800_000_000.0
BIG_BODY = b" " * (1024 * 1024 + 1)


@pytest.fixture
def idp() -> FakeIdentityProvider:
    return FakeIdentityProvider()


@pytest.fixture
def store() -> InMemoryStore:
    return InMemoryStore()


@pytest.fixture
def limiter(store: InMemoryStore) -> RateLimiter:
    return RateLimiter(store, POLICY, clock=lambda: NOW)


async def burn(
    http: AsyncClient, token: str, calls: int, tool: str = "get_service_health"
) -> list[Response]:
    return [await call(http, tool, {}, token) for _ in range(calls)]


async def test_a_principal_over_its_burst_is_told_when_to_come_back(
    idp: FakeIdentityProvider, limiter: RateLimiter
) -> None:
    async with serve(idp, limiter=limiter) as http:
        token = idp.token()
        within = await burn(http, token, 20)
        over = await health(http, token)

    assert [r.status_code for r in within] == [200] * 20
    assert over.status_code == 429
    assert over.headers["retry-after"] == "1"
    assert over.headers["ratelimit-policy"] == '"principal";q=60;w=60, "client";q=300;w=60'
    assert over.headers["ratelimit"].startswith('"principal";r=0;t=')
    error = over.json()["error"]
    assert error["code"] == "rate_limited"
    assert error["retry_after_s"] == pytest.approx(1.0)
    assert error["trace_id"]


async def test_a_call_that_is_allowed_says_how_much_is_left(
    idp: FakeIdentityProvider, limiter: RateLimiter
) -> None:
    async with serve(idp, limiter=limiter) as http:
        first = await health(http, idp.token())

    assert first.status_code == 200
    assert first.headers["ratelimit"] == '"principal";r=19;t=1'
    assert first.headers["ratelimit-policy"].startswith('"principal";q=60;w=60')


async def test_costly_tools_hit_the_limit_sooner(
    idp: FakeIdentityProvider, limiter: RateLimiter
) -> None:
    async with serve(idp, limiter=limiter) as http:
        token = idp.token()
        writes = await burn(http, token, 5, "flag_transaction_for_review")
        reads = await health(http, token)

    assert [r.status_code for r in writes] == [200] * 4 + [429]
    assert reads.status_code == 429  # the refused write took nothing, but 20 tokens are spent


async def test_every_mcp_request_is_charged_not_only_tool_calls(
    idp: FakeIdentityProvider, limiter: RateLimiter
) -> None:
    listing = {"jsonrpc": "2.0", "id": 1, "method": "tools/list"}
    async with serve(idp, limiter=limiter) as http:
        token = idp.token()
        codes = [(await rpc(http, listing, token)).status_code for _ in range(21)]

    assert codes == [200] * 20 + [429]


async def test_one_principal_running_dry_leaves_the_next_unaffected(
    idp: FakeIdentityProvider, limiter: RateLimiter
) -> None:
    async with serve(idp, limiter=limiter) as http:
        await burn(http, idp.token(sub="greedy"), 21)
        polite = await health(http, idp.token(sub="polite"))

    assert polite.status_code == 200


async def test_principals_of_one_client_share_its_ceiling(
    idp: FakeIdentityProvider, limiter: RateLimiter
) -> None:
    async with serve(idp, limiter=limiter) as http:
        for n in range(5):
            await burn(http, idp.token(sub=f"staff-{n}"), 20)
        sixth = await health(http, idp.token(sub="staff-fresh"))

    assert sixth.status_code == 429
    assert sixth.headers["ratelimit"].startswith('"client";r=0;t=')


async def test_anonymous_and_unverifiable_calls_are_refused_without_touching_a_bucket(
    idp: FakeIdentityProvider, limiter: RateLimiter, store: InMemoryStore
) -> None:
    async with serve(idp, limiter=limiter) as http:
        anonymous = [await health(http, None) for _ in range(30)]
        forged = [await health(http, idp.token(expires_in_s=-60)) for _ in range(30)]
        untouched = await store.get("rl#c#console")
        first_real_call = await burn(http, idp.token(), 20)

    assert {r.status_code for r in anonymous + forged} == {401}
    assert untouched is None
    assert [r.status_code for r in first_real_call] == [200] * 20


async def test_the_probes_are_never_limited(
    idp: FakeIdentityProvider, limiter: RateLimiter
) -> None:
    async with serve(idp, limiter=limiter) as http:
        codes = [(await http.get("/healthz")).status_code for _ in range(200)]

    assert set(codes) == {200}


async def test_a_body_too_large_to_read_is_refused_before_it_is_buffered(
    idp: FakeIdentityProvider, limiter: RateLimiter, store: InMemoryStore
) -> None:
    async with serve(idp, limiter=limiter) as http:
        response = await http.post(
            "/mcp",
            headers={
                "Authorization": f"Bearer {idp.token()}",
                "Accept": "application/json, text/event-stream",
                "Content-Type": "application/json",
            },
            content=BIG_BODY,
        )

    assert response.status_code == 413
    assert response.json()["error"]["code"] == "invalid_argument"
    assert await store.get("rl#c#console") is None
