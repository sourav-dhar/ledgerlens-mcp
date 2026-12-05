"""Stage 6: each tool call has a budget, and core-api is told when it runs out (LLD §2)."""

import time
from typing import Any

import pytest
from fastmcp import Client
from gateway_harness import FakeCoreApi, access_token, gateway
from gateway_http import call, serve
from identity_provider import FakeIdentityProvider

from core_api.budget import MARGIN_S
from kosha_domain.ids import IdPrefix, new_id
from kosha_resilience import Deadline
from mcp_gateway.deadline import DOWNSTREAM_MARGIN_S, MIN_BUDGET_S, START_FLOOR_S

pytestmark = pytest.mark.anyio

CUSTOMER_ID = new_id(IdPrefix.CUSTOMER)
DEADLINE_HEADER = "X-Request-Deadline"


async def _call(core: FakeCoreApi, tool: str, args: dict[str, Any]) -> Any:
    async with Client(gateway(core, access_token())) as client:
        return await client.call_tool(tool, args, raise_on_error=False)


async def test_core_api_is_told_the_tools_deadline_less_the_hop_margin() -> None:
    core = FakeCoreApi()  # no routes: it answers 404, but the request it saw is what we read
    before = time.time()

    await _call(core, "get_customer_profile", {"customer_id": CUSTOMER_ID})

    after = time.time()
    told = Deadline.from_header(core.last.headers.get(DEADLINE_HEADER))
    assert told is not None
    # The lookup's budget is 5 s (LLD §2 table); core-api gets 150 ms less (resilience LLD §2).
    assert before + 5.0 - 0.15 - 0.01 <= told.at <= after + 5.0 - 0.15 + 0.01


CLIENT_TIMEOUT = "X-Client-Timeout-Ms"


async def _told_over_http(client_timeout_ms: str) -> tuple[FakeCoreApi, float, Deadline | None]:
    idp, core = FakeIdentityProvider(), FakeCoreApi()
    async with serve(idp, core_api=core) as http:
        before = time.time()
        await call(
            http,
            "get_customer_profile",
            {"customer_id": CUSTOMER_ID},
            idp.token(),
            headers={CLIENT_TIMEOUT: client_timeout_ms},
        )
    return core, before, Deadline.from_header(core.last.headers.get(DEADLINE_HEADER))


async def test_a_client_that_will_wait_less_than_the_budget_shortens_it() -> None:
    _, before, told = await _told_over_http("2000")

    assert told is not None
    assert told.at == pytest.approx(before + 2.0 - 0.15, abs=0.5)


@pytest.mark.parametrize("hint", ["60000", "soon", "-5", "0", "2.5"])
async def test_a_hint_that_is_longer_or_unusable_never_lengthens_the_budget(hint: str) -> None:
    _, before, told = await _told_over_http(hint)

    assert told is not None
    assert told.at == pytest.approx(before + 5.0 - 0.15, abs=0.5)  # the tool's own budget


async def test_a_budget_too_small_to_do_anything_with_is_refused_before_core_api_is_asked() -> None:
    idp, core = FakeIdentityProvider(), FakeCoreApi()
    async with serve(idp, core_api=core) as http:
        response = await call(
            http,
            "get_customer_profile",
            {"customer_id": CUSTOMER_ID},
            idp.token(),
            headers={CLIENT_TIMEOUT: "100"},
        )

    result = response.json()["result"]
    assert result["isError"]
    assert result["structuredContent"]["error"]["code"] == "deadline_exceeded"
    assert core.requests == []


@pytest.mark.parametrize(("client_timeout_ms", "refused"), [("400", True), ("450", False)])
async def test_the_minimum_budget_is_the_two_hop_floor_plus_room_to_work(
    client_timeout_ms: str, refused: bool
) -> None:
    idp, core = FakeIdentityProvider(), FakeCoreApi()
    async with serve(idp, core_api=core) as http:
        response = await call(
            http,
            "get_customer_profile",
            {"customer_id": CUSTOMER_ID},
            idp.token(),
            headers={CLIENT_TIMEOUT: client_timeout_ms},
        )

    code = response.json()["result"]["structuredContent"]["error"]["code"]
    assert (code == "deadline_exceeded") is refused
    assert (core.requests == []) is refused


def test_the_gateways_view_of_core_apis_margin_is_core_apis_own() -> None:
    # The gateway cannot import core-api at run time; a test can. If core-api changes its
    # margin and the gateway keeps sending requests with less than that left, core-api refuses
    # them as 504s and the gateway's breaker counts those against it.
    assert DOWNSTREAM_MARGIN_S == MARGIN_S


def test_the_minimum_budget_is_the_floor_plus_two_hundred_milliseconds_to_work_in() -> None:
    assert pytest.approx(START_FLOOR_S + 0.2) == MIN_BUDGET_S
