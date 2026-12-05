"""Load shedding through the real container (MAX_IN_FLIGHT is 3 in compose.e2e.yaml).

Forty callers at once, each a principal of its own so none is rate limited, against a query
that really reads the database: the instance answers what it has room for and sheds the rest
with `503` and `Retry-After`, then has room again.
"""

import asyncio

import httpx
import pytest
from e2e_stack import GATEWAY, MCP_HEADERS, CallerFactory, Seed, rpc_body

from mcp_gateway.auth.scopes import Role

pytestmark = pytest.mark.anyio


async def test_an_instance_over_its_limit_sheds_the_surplus_and_recovers(
    caller: CallerFactory, seed: Seed
) -> None:
    arguments = {"account_id": seed.busy_account_id, "limit": 100}
    callers = [caller(Role.ANALYST) for _ in range(40)]

    async def one(http: httpx.AsyncClient, token: str) -> httpx.Response:
        return await http.post(
            f"{GATEWAY}/mcp",
            headers={**MCP_HEADERS, "Authorization": f"Bearer {token}"},
            json=rpc_body("search_transactions", arguments),
        )

    async with httpx.AsyncClient(timeout=30) as http:
        answers = await asyncio.gather(*(one(http, c.token) for c in callers))
        probe = await http.get(f"{GATEWAY}/healthz")
        after = await one(http, caller(Role.ANALYST).token)

    statuses = [r.status_code for r in answers]
    shed = [r for r in answers if r.status_code == 503]
    assert set(statuses) <= {200, 503}
    assert shed, "forty simultaneous queries against three slots should have shed some"
    assert statuses.count(200) >= 3
    assert {r.headers["retry-after"] for r in shed} == {"1"}
    assert {r.json()["error"]["code"] for r in shed} == {"overloaded"}
    assert probe.status_code == 200
    assert after.status_code == 200
