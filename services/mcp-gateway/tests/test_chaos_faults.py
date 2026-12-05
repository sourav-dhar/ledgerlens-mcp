"""What each chaos fault does to a call, seen through a real tool call (resilience LLD §9).

The faults are injected under the core-api client, so they travel the retry policy, the
breaker and the error mapping a real outage would. Nothing here waits for real: sleeping is
recorded, and the gamble behind ``p`` is scripted.
"""

from collections.abc import Iterator
from datetime import UTC, datetime, timedelta
from typing import Any
from uuid import uuid4

import httpx
import pytest
from chaos_header import CHAOS_KEY, HEADER, OPERATOR, chaos_header
from fake_screening import FakeScreeningSim
from gateway_harness import FakeCoreApi
from gateway_http import call, serve
from identity_provider import FakeIdentityProvider

from core_api.schemas.cases import Dispute
from core_api.schemas.customers import CustomerSearchResult
from kosha_domain.ids import IdPrefix, new_id
from kosha_domain.lifecycles import DisputeStatus
from kosha_domain.vocabulary import DisputeReason
from mcp_gateway.auth.scopes import Role
from mcp_gateway.chaos import Effects

pytestmark = pytest.mark.anyio

ENABLED: dict[str, Any] = {
    "chaos_enabled": True,
    "chaos_key": CHAOS_KEY,
    "chaos_operator_clients": OPERATOR,
}


class Stage:
    """The world the faults act on: a clock that never really waits, and dice that are loaded."""

    def __init__(self, rolls: Iterator[float] | None = None) -> None:
        self.slept: list[float] = []
        self._rolls = rolls or iter(())
        self.attempts = 0
        """Downstream attempts the faults were asked about."""

    async def sleep(self, seconds: float) -> None:
        self.slept.append(seconds)

    def roll(self) -> float:
        self.attempts += 1
        return next(self._rolls, 0.0)

    @property
    def effects(self) -> Effects:
        return Effects(sleep=self.sleep, random=self.roll)


@pytest.fixture
def idp() -> FakeIdentityProvider:
    return FakeIdentityProvider()


@pytest.fixture
def core() -> FakeCoreApi:
    return FakeCoreApi({"GET /v1/customers": CustomerSearchResult(customers=[])})


async def _search(http: Any, idp: FakeIdentityProvider, header: str | None) -> dict[str, Any]:
    return await _tool(http, idp, header, "search_customers", {"name": "Ravi"})


async def _tool(
    http: Any,
    idp: FakeIdentityProvider,
    header: str | None,
    tool: str,
    arguments: dict[str, Any],
    *,
    role: Role = Role.ANALYST,
) -> dict[str, Any]:
    response = await call(
        http,
        tool,
        arguments,
        idp.token(role, sub=OPERATOR, client_id=OPERATOR),
        None if header is None else {HEADER: header},
    )
    body: dict[str, Any] = response.json()["result"]
    return body


async def test_latency_delays_each_attempt_before_core_api_is_asked(
    idp: FakeIdentityProvider, core: FakeCoreApi
) -> None:
    stage = Stage()

    async with serve(idp, core_api=core, chaos_effects=stage.effects, **ENABLED) as http:
        result = await _search(http, idp, chaos_header("latency", ms="2500"))

    assert not result["isError"]
    assert stage.slept == [2.5]
    assert len(core.requests) == 1


async def test_a_fault_aimed_at_another_downstream_leaves_core_api_alone(
    idp: FakeIdentityProvider, core: FakeCoreApi
) -> None:
    stage = Stage()

    async with serve(idp, core_api=core, chaos_effects=stage.effects, **ENABLED) as http:
        result = await _search(http, idp, chaos_header("error", target="screening-sim"))

    assert not result["isError"]
    assert len(core.requests) == 1


def _code(result: dict[str, Any]) -> str:
    assert result["isError"], result
    code: str = result["structuredContent"]["error"]["code"]
    return code


async def test_a_timeout_hangs_each_attempt_until_the_attempt_cap_ends_it(
    idp: FakeIdentityProvider, core: FakeCoreApi
) -> None:
    stage = Stage()

    async with serve(
        idp,
        core_api=core,
        chaos_effects=stage.effects,
        core_api_read_attempt_cap_s=0.05,
        **ENABLED,
    ) as http:
        result = await _search(http, idp, chaos_header("timeout"))

    assert _code(result) == "deadline_exceeded"
    assert stage.attempts == 3  # every attempt the policy allows, each one cut off
    assert core.requests == []


async def test_an_error_that_strikes_once_is_retried_away(
    idp: FakeIdentityProvider, core: FakeCoreApi
) -> None:
    stage = Stage(iter([0.1, 0.9]))  # p is 0.5: the first attempt is struck, the second is not

    async with serve(idp, core_api=core, chaos_effects=stage.effects, **ENABLED) as http:
        result = await _search(http, idp, chaos_header("error", p="0.5"))

    assert not result["isError"]
    assert stage.attempts == 2
    assert len(core.requests) == 1


async def test_a_persistent_error_opens_the_breaker_and_then_even_plain_calls_are_refused(
    idp: FakeIdentityProvider, core: FakeCoreApi
) -> None:
    stage = Stage()
    async with serve(
        idp,
        core_api=core,
        chaos_effects=stage.effects,
        core_api_breaker_window=4,
        **ENABLED,
    ) as http:
        struck = [await _search(http, idp, chaos_header("error")) for _ in range(3)]
        plain = await _search(http, idp, None)  # no header: only the breaker can refuse it

    assert {_code(result) for result in struck} == {"dependency_unavailable"}
    assert struck[0]["structuredContent"]["error"]["retry_after_s"] == 1  # core-api's own hint
    assert _code(plain) == "dependency_unavailable"
    assert core.requests == []


async def test_a_connection_reset_is_retried_and_then_reported_as_unavailable(
    idp: FakeIdentityProvider, core: FakeCoreApi
) -> None:
    stage = Stage()

    async with serve(idp, core_api=core, chaos_effects=stage.effects, **ENABLED) as http:
        result = await _search(http, idp, chaos_header("reset"))

    assert _code(result) == "dependency_unavailable"
    assert stage.attempts == 3
    assert core.requests == []


NOW = datetime(2026, 11, 20, 9, 30, tzinfo=UTC)
DISPUTE = Dispute(
    dispute_id=new_id(IdPrefix.DISPUTE),
    txn_id=new_id(IdPrefix.TRANSACTION),
    txn_initiated_at=NOW,
    customer_id=new_id(IdPrefix.CUSTOMER),
    reason_code=DisputeReason.FAILED_BUT_DEBITED,
    amount_paise=25_000,
    status=DisputeStatus.RAISED,
    tat_due_at=NOW + timedelta(days=1),
    compensation_paise=10_000,
    created_by="staff-0042",
    created_at=NOW,
)


class CommittingCoreApi(FakeCoreApi):
    """core-api as a write sees it: the first request under a key commits, a repeat replays."""

    def __init__(self) -> None:
        super().__init__(
            {"POST /v1/disputes": httpx.Response(201, content=DISPUTE.model_dump_json().encode())}
        )
        self.committed: dict[str, httpx.Response] = {}
        self.deliveries: list[str] = []

    async def handle_async_request(self, request: httpx.Request) -> httpx.Response:
        response = await super().handle_async_request(request)
        key = request.headers.get("Idempotency-Key")
        if request.method != "POST" or key is None:
            return response
        self.deliveries.append(key)
        if key in self.committed:
            stored = self.committed[key]
            return httpx.Response(
                stored.status_code, content=stored.content, headers={"Idempotent-Replayed": "true"}
            )
        self.committed[key] = response
        return response


async def test_a_response_lost_after_the_commit_is_replayed_to_the_retry_not_written_twice(
    idp: FakeIdentityProvider,
) -> None:
    core = CommittingCoreApi()
    key = str(uuid4())
    stage = Stage(iter([0.0, 0.9]))  # the first answer is lost; the retry gets through

    async with serve(idp, core_api=core, chaos_effects=stage.effects, **ENABLED) as http:
        result = await _tool(
            http,
            idp,
            chaos_header("lost", p="0.5"),
            "raise_dispute",
            {
                "txn_id": DISPUTE.txn_id,
                "reason_code": "failed_but_debited",
                "idempotency_key": key,
                "confirm": True,
            },
            role=Role.COMPLIANCE_OFFICER,
        )

    assert not result["isError"], result
    dispute = result["structuredContent"]
    assert (dispute["dispute_id"], dispute["replayed"]) == (DISPUTE.dispute_id, True)
    assert core.deliveries == [key, key]  # delivered twice, under one key...
    assert list(core.committed) == [key]  # ...so committed once


# --------------------------------------------------------------- the screening vendor


async def _screen(http: Any, idp: FakeIdentityProvider, header: str | None) -> dict[str, Any]:
    return await _tool(http, idp, header, "screen_entity", {"name": "Ravi Kumar"})


async def _breakers(http: Any, idp: FakeIdentityProvider) -> dict[str, str]:
    health = await _tool(http, idp, None, "get_service_health", {})
    return {d["name"]: d["breaker_state"] for d in health["structuredContent"]["dependencies"]}


async def test_an_error_aimed_at_the_vendor_defers_the_screening_and_never_reaches_it(
    idp: FakeIdentityProvider, core: FakeCoreApi
) -> None:
    stage, vendor = Stage(), FakeScreeningSim()

    async with serve(
        idp, core_api=core, screening=vendor, chaos_effects=stage.effects, **ENABLED
    ) as http:
        result = await _screen(http, idp, chaos_header("error", target="screening-sim"))

    assert not result["isError"]
    assert result["structuredContent"]["status"] == "deferred"
    assert result["structuredContent"]["reason"] == "vendor_unavailable"
    assert result["structuredContent"]["retry_after_s"] == 1.0  # the injected 503's own hint
    assert stage.attempts == 2  # the vendor's attempts, the retry among them
    assert vendor.requests == []


async def test_a_persistent_vendor_error_opens_the_vendors_breaker_and_only_that_one(
    idp: FakeIdentityProvider, core: FakeCoreApi
) -> None:
    stage, vendor = Stage(), FakeScreeningSim()

    async with serve(
        idp,
        core_api=core,
        screening=vendor,
        chaos_effects=stage.effects,
        screening_breaker_window=2,
        **ENABLED,
    ) as http:
        header = chaos_header("error", target="screening-sim")
        struck = [await _screen(http, idp, header) for _ in range(2)]
        plain = await _screen(http, idp, None)  # no header: only the breaker can defer it
        breakers = await _breakers(http, idp)

    assert [r["structuredContent"]["reason"] for r in struck] == ["vendor_unavailable"] * 2
    assert not plain["isError"]
    assert plain["structuredContent"]["reason"] == "circuit_open"
    assert breakers == {"core-api": "closed", "screening-sim": "open"}
    assert vendor.requests == []


async def test_a_fault_aimed_at_core_api_does_not_strike_a_screening(
    idp: FakeIdentityProvider, core: FakeCoreApi
) -> None:
    stage, vendor = Stage(), FakeScreeningSim()

    async with serve(
        idp, core_api=core, screening=vendor, chaos_effects=stage.effects, **ENABLED
    ) as http:
        result = await _screen(http, idp, chaos_header("error", target="core-api"))

    assert result["structuredContent"]["status"] == "completed"
    assert len(vendor.requests) == 1


async def test_with_chaos_disabled_a_signed_header_aimed_at_the_vendor_is_ignored(
    idp: FakeIdentityProvider, core: FakeCoreApi
) -> None:
    vendor = FakeScreeningSim()
    off: dict[str, Any] = {**ENABLED, "chaos_enabled": False}

    async with serve(idp, core_api=core, screening=vendor, **off) as http:
        result = await _screen(http, idp, chaos_header("error", target="screening-sim"))

    assert result["structuredContent"]["status"] == "completed"
    assert len(vendor.requests) == 1
