"""Rate limiting through the real container, with its buckets in the real (LocalStack) table.

The in-process tests prove the policy; these prove the deployment: that a call is charged its
tool's weight, that principals of one client share its ceiling, that the `429` carries the
headers an agent paces itself by, and that the buckets really live in DynamoDB.
"""

import math
import uuid

import httpx
import pytest
from e2e_stack import (
    GATEWAY,
    MCP_HEADERS,
    CallerFactory,
    rpc_body,
    stored_tokens,
)
from identity_provider import FakeIdentityProvider

from mcp_gateway.auth.scopes import Role

pytestmark = pytest.mark.anyio


async def call(
    http: httpx.AsyncClient, token: str, tool: str = "get_service_health"
) -> httpx.Response:
    return await http.post(
        f"{GATEWAY}/mcp",
        headers={**MCP_HEADERS, "Authorization": f"Bearer {token}"},
        json=rpc_body(tool, {"query": "structuring"} if tool == "search_knowledge_base" else {}),
    )


async def test_a_costly_tool_runs_a_principal_dry_sooner_and_the_429_says_when_to_return(
    caller: CallerFactory,
) -> None:
    who = caller(Role.ANALYST)
    async with httpx.AsyncClient() as http:
        answers = [await call(http, who.token, "search_knowledge_base") for _ in range(7)]

    assert [r.status_code for r in answers] == [200] * 6 + [429]  # 3 tokens each, 20 in the bucket
    refused = answers[-1]
    assert refused.headers["retry-after"] in {"1", "2"}
    assert refused.headers["ratelimit-policy"] == '"principal";q=60;w=60, "client";q=300;w=60'
    assert refused.headers["ratelimit"].startswith('"principal";r=')
    error = refused.json()["error"]
    assert error["code"] == "rate_limited"
    assert 0 < error["retry_after_s"] <= 3
    assert math.ceil(error["retry_after_s"]) == int(refused.headers["retry-after"])
    assert answers[0].headers["ratelimit"].startswith('"principal";r=17')


async def test_the_buckets_live_in_dynamodb(caller: CallerFactory) -> None:
    who = caller(Role.ANALYST)
    async with httpx.AsyncClient() as http:
        for _ in range(6):
            await call(http, who.token, "search_knowledge_base")

    principal = stored_tokens(f"rl#p#{who.client_id}#{who.sub}")
    client = stored_tokens(f"rl#c#{who.client_id}")
    assert principal is not None
    assert client is not None
    assert 1 <= principal <= 6  # 20 - 6 x 3, plus a little refill while the calls ran
    assert 81 <= client <= 87  # 100 - 18, with the same


async def test_principals_of_one_client_share_its_ceiling_and_no_other_client_feels_it(
    idp: FakeIdentityProvider, caller: CallerFactory
) -> None:
    """Principals take turns, each stopping well short of its own limit, until the client's
    ceiling refuses one. How many calls that takes depends on how fast this machine and the
    gateway are (the client's bucket refills as they run), so the test asks only what must
    hold: the first refusal comes from the *client's* bucket, never a principal's own."""
    client_id = f"e2e-shared-ceiling-{uuid.uuid4().hex[:8]}"  # unique: buckets outlive a run
    per_principal = 10  # half of one principal's burst
    refused: httpx.Response | None = None
    served = 0
    async with httpx.AsyncClient() as http:
        for n in range(60):
            token = idp.token(Role.ANALYST, sub=f"e2e-staff-{n}", client_id=client_id)
            for _ in range(per_principal):
                answer = await call(http, token)
                if answer.status_code == 429:
                    refused = answer
                    break
                assert answer.status_code == 200
                served += 1
            if refused is not None:
                break
        elsewhere = await call(http, caller(Role.ANALYST).token)

    assert refused is not None, f"{served} calls never reached the client's ceiling"
    assert refused.headers["ratelimit"].startswith('"client";r=0'), refused.headers["ratelimit"]
    assert served >= 100, "the client's ceiling is 100 tokens: it cannot refuse before that"
    assert elsewhere.status_code == 200


async def test_one_principal_running_dry_does_not_starve_its_neighbour(
    idp: FakeIdentityProvider,
) -> None:
    client_id = f"e2e-shared-fairness-{uuid.uuid4().hex[:8]}"  # unique: buckets outlive a run
    greedy = idp.token(Role.ANALYST, sub="e2e-greedy", client_id=client_id)
    polite = idp.token(Role.ANALYST, sub="e2e-polite", client_id=client_id)
    async with httpx.AsyncClient() as http:
        greedy_answers = [(await call(http, greedy)).status_code for _ in range(22)]
        polite_answer = await call(http, polite)

    assert greedy_answers == [200] * 20 + [429, 429]
    assert polite_answer.status_code == 200


async def test_a_refused_call_costs_the_principal_nothing(caller: CallerFactory) -> None:
    who = caller(Role.ANALYST)
    key = f"rl#p#{who.client_id}#{who.sub}"
    async with httpx.AsyncClient() as http:
        # Drain until the first refusal, however fast the machine is: the bucket refills at one
        # token a second, so a fixed count of calls assumes a speed (it failed on a slow runner).
        for _ in range(60):
            if (await call(http, who.token)).status_code == 429:
                break
        else:
            pytest.fail("the principal's bucket never ran dry")
        before = stored_tokens(key)
        later = [await call(http, who.token) for _ in range(5)]
    after = stored_tokens(key)

    assert before is not None
    assert after is not None
    served = sum(1 for r in later if r.status_code == 200)  # only a refill lets a call through
    assert after >= before - served, (before, after, served)  # the refusals themselves took nothing
    assert any(r.status_code == 429 for r in later)


async def test_the_probes_are_never_limited() -> None:
    async with httpx.AsyncClient() as http:
        statuses = {(await http.get(f"{GATEWAY}/healthz")).status_code for _ in range(60)}

    assert statuses == {200}
