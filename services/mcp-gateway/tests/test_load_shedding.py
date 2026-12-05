"""Load shedding over the deployed transport (resilience LLD §7, pipeline stage 1).

An instance already serving as many MCP requests as it was told to answers the next with
`503` and `Retry-After` rather than queueing it, and does so before authentication, because
a request that will be refused should not first cost a signature verification. Health probes
are never shed: the platform decides whether to keep an instance by asking them.
"""

import anyio
import httpx
import pytest
from gateway_harness import FakeCoreApi
from gateway_http import call, health, serve
from identity_provider import FakeIdentityProvider
from starlette.types import Receive, Scope, Send

from mcp_gateway.middleware.load_shed import LoadShed

pytestmark = pytest.mark.anyio

CUSTOMER = "cus_01ARZ3NDEKTSV4RRFFQ69G5FAV"


class HeldCoreApi(FakeCoreApi):
    """A core-api that keeps customer lookups waiting until the test lets them go."""

    def __init__(self) -> None:
        super().__init__()
        self.release = anyio.Event()
        self.waiting = 0
        self._wanted = 0
        self._reached = anyio.Event()

    async def handle_async_request(self, request: httpx.Request) -> httpx.Response:
        if request.url.path.startswith("/v1/customers/"):
            self.waiting += 1
            if self.waiting >= self._wanted:
                self._reached.set()
            await self.release.wait()
        return await super().handle_async_request(request)

    async def until_waiting(self, count: int) -> None:
        """Return once ``count`` lookups are being held."""
        self._wanted = count
        if self.waiting >= count:
            return
        with anyio.fail_after(3):
            await self._reached.wait()


@pytest.fixture
def idp() -> FakeIdentityProvider:
    return FakeIdentityProvider()


async def lookup(http: httpx.AsyncClient, token: str) -> int:
    return (await call(http, "get_customer_profile", {"customer_id": CUSTOMER}, token)).status_code


async def test_a_request_over_the_in_flight_limit_is_shed_with_when_to_retry(
    idp: FakeIdentityProvider,
) -> None:
    core_api = HeldCoreApi()
    results: dict[str, httpx.Response] = {}
    async with (
        serve(idp, core_api=core_api, max_in_flight=2) as http,
        anyio.create_task_group() as tg,
    ):
        token = idp.token()
        tg.start_soon(lookup, http, token)
        tg.start_soon(lookup, http, token)
        await core_api.until_waiting(2)
        results["shed"] = await health(http, token)
        core_api.release.set()

    shed = results["shed"]
    assert shed.status_code == 503
    assert shed.headers["retry-after"] == "1"
    error = shed.json()["error"]
    assert error["code"] == "overloaded"
    assert error["retry_after_s"] == 1
    assert error["trace_id"]


async def test_capacity_returns_as_soon_as_the_held_requests_finish(
    idp: FakeIdentityProvider,
) -> None:
    core_api = HeldCoreApi()
    async with serve(idp, core_api=core_api, max_in_flight=2) as http:
        token = idp.token()
        async with anyio.create_task_group() as tg:
            tg.start_soon(lookup, http, token)
            tg.start_soon(lookup, http, token)
            await core_api.until_waiting(2)
            core_api.release.set()
        after = await health(http, token)

    assert after.status_code == 200


async def test_a_shed_request_is_refused_before_it_is_authenticated(
    idp: FakeIdentityProvider,
) -> None:
    """A token signed by a key the gateway has not seen costs a JWKS fetch to verify; a shed
    request must not cost it."""
    core_api = HeldCoreApi()
    results: dict[str, int] = {}
    async with (
        serve(idp, core_api=core_api, max_in_flight=1, jwks_refresh_interval_s=0) as http,
        anyio.create_task_group() as tg,
    ):
        tg.start_soon(lookup, http, idp.token())
        await core_api.until_waiting(1)
        idp.rotate("key-2")
        fetches = idp.jwks_fetches
        results["anonymous"] = (await health(http, None)).status_code
        results["new_key"] = (await health(http, idp.token(kid="key-2"))).status_code
        results["extra_fetches"] = idp.jwks_fetches - fetches
        core_api.release.set()

    assert results == {"anonymous": 503, "new_key": 503, "extra_fetches": 0}


async def test_the_probes_answer_however_busy_the_instance_is(idp: FakeIdentityProvider) -> None:
    core_api = HeldCoreApi()
    probes: list[int] = []
    async with (
        serve(idp, core_api=core_api, max_in_flight=1) as http,
        anyio.create_task_group() as tg,
    ):
        tg.start_soon(lookup, http, idp.token())
        await core_api.until_waiting(1)
        probes.extend([(await http.get(path)).status_code for path in ("/healthz", "/readyz")])
        core_api.release.set()

    assert probes == [200, 200]


async def test_requests_the_server_refuses_do_not_leak_slots(idp: FakeIdentityProvider) -> None:
    async with serve(idp, max_in_flight=1) as http:
        for _ in range(5):
            refused = await http.post(
                "/mcp",
                headers={
                    "Authorization": f"Bearer {idp.token()}",
                    "Accept": "application/json, text/event-stream",
                },
                content=b"{not json",
            )
            assert refused.status_code != 503
        after = await health(http, idp.token())

    assert after.status_code == 200


async def test_a_request_that_crashes_releases_its_slot() -> None:
    async def crashing(scope: Scope, receive: Receive, send: Send) -> None:
        raise RuntimeError

    async def dispatch(shed: LoadShed) -> None:
        scope: Scope = {"type": "http", "method": "POST", "path": "/mcp"}

        async def receive() -> dict[str, object]:
            return {"type": "http.request"}

        async def send(_: dict[str, object]) -> None: ...

        with pytest.raises(RuntimeError):
            await shed(scope, receive, send)  # pyright: ignore[reportArgumentType]

    shed = LoadShed(crashing, max_in_flight=1, mcp_path="/mcp")

    await dispatch(shed)
    await dispatch(shed)

    assert shed.in_flight == 0
