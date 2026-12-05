"""The gateway's client for the screening vendor: its own policy, its own limiter.

The vendor is scripted with `httpx.MockTransport`; nothing here talks to a running
simulator. Time never passes: the retry pause is a no-op and the limiter reads a `FakeClock`.
"""

import asyncio
from collections.abc import Callable
from datetime import UTC, datetime
from typing import Any

import httpx
import pytest
from fake_time import FakeClock

from kosha_domain.vocabulary import ListSource, ScreeningDecision
from kosha_resilience import BreakerState, Deadline
from mcp_gateway.clients.screening import (
    Deferred,
    OutboundLimiter,
    Screened,
    ScreeningVendor,
)
from mcp_gateway.deadline import CURRENT, DEADLINE_HEADER
from mcp_gateway.errors import DeadlineExceededError, InternalError, InvalidArgumentError
from mcp_gateway.resilience import screening_policy
from mcp_gateway.settings import Settings

pytestmark = pytest.mark.anyio

type Handler = Callable[[httpx.Request], httpx.Response]

CLEAR: dict[str, Any] = {
    "vendor_ref": "VND-0123456789",
    "decision": "clear",
    "matches": [],
    "screened_at": "2026-12-05T10:15:00Z",
}
POTENTIAL: dict[str, Any] = {
    "vendor_ref": "VND-abcdef0123",
    "decision": "potential_match",
    "matches": [{"list_source": "OFAC_SDN", "matched_name": "Ravi Kumarr", "match_score": 0.91}],
    "screened_at": "2026-12-05T10:15:01Z",
}


async def _no_sleep(_: float) -> None:
    """Retries do not wait in these tests."""


class Script:
    """A transport that answers from a list, one outcome per request, and keeps the requests."""

    def __init__(self, *outcomes: httpx.Response | Exception) -> None:
        self._outcomes = list(outcomes)
        self.requests: list[httpx.Request] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        outcome = self._outcomes.pop(0) if len(self._outcomes) > 1 else self._outcomes[0]
        if isinstance(outcome, Exception):
            raise outcome
        return outcome


def _unavailable() -> httpx.Response:
    return httpx.Response(
        503,
        json={"error": {"code": "unavailable", "message": "the vendor is busy"}},
        headers={"Retry-After": "1"},
    )


def _vendor(
    handler: Handler,
    *,
    clock: FakeClock | None = None,
    **settings: float,
) -> ScreeningVendor:
    configured = Settings.model_validate({"screening_retry_base_s": 0, **settings})
    clock = clock or FakeClock()
    http = httpx.AsyncClient(transport=httpx.MockTransport(handler), base_url="http://vendor")
    return ScreeningVendor(
        http,
        policy=screening_policy(configured, clock=clock, sleep=_no_sleep),
        limiter=OutboundLimiter(
            configured.screening_rate_per_s, configured.screening_burst, clock=clock
        ),
        circuit_retry_after_s=configured.screening_breaker_open_for_s,
    )


async def test_a_clear_answer_comes_back_typed() -> None:
    script = Script(httpx.Response(200, json=CLEAR))

    answer = await _vendor(script).screen("Ravi Kumar")

    assert answer == Screened(
        vendor_ref="VND-0123456789",
        decision=ScreeningDecision.CLEAR,
        matches=[],
        screened_at=datetime(2026, 12, 5, 10, 15, tzinfo=UTC),
    )
    [request] = script.requests
    assert (request.method, request.url.path) == ("POST", "/v1/screen")
    assert request.read() == b'{"name":"Ravi Kumar"}'


async def test_a_match_names_its_list_and_score() -> None:
    answer = await _vendor(Script(httpx.Response(200, json=POTENTIAL))).screen("Ravi Kumar")

    assert isinstance(answer, Screened)
    assert answer.decision is ScreeningDecision.POTENTIAL_MATCH
    [match] = answer.matches
    assert (match.list_source, match.matched_name, match.match_score) == (
        ListSource.OFAC_SDN,
        "Ravi Kumarr",
        0.91,
    )


@pytest.mark.parametrize(
    "transient",
    [
        _unavailable(),
        httpx.Response(502),
        httpx.Response(504),
        httpx.ConnectError("refused"),
        httpx.ReadTimeout("no answer"),
    ],
    ids=["503", "502", "504", "connect error", "timeout"],
)
async def test_a_transient_failure_is_retried_once(transient: httpx.Response | Exception) -> None:
    script = Script(transient, httpx.Response(200, json=CLEAR))

    answer = await _vendor(script).screen("Ravi Kumar")

    assert isinstance(answer, Screened)
    assert len(script.requests) == 2


async def test_a_vendor_error_that_repeating_cannot_fix_is_not_retried() -> None:
    script = Script(httpx.Response(500), httpx.Response(200, json=CLEAR))

    answer = await _vendor(script).screen("Ravi Kumar")

    assert isinstance(answer, Deferred)
    assert len(script.requests) == 1


async def test_a_vendor_that_stays_down_defers_with_the_wait_it_asked_for() -> None:
    script = Script(_unavailable())

    answer = await _vendor(script).screen("Ravi Kumar")

    assert answer == Deferred("vendor_unavailable", 1.0)
    assert len(script.requests) == 2  # the first attempt and its one retry


async def test_a_vendor_that_gives_no_wait_defers_with_a_default() -> None:
    answer = await _vendor(Script(httpx.ConnectError("refused"))).screen("Ravi Kumar")

    assert answer == Deferred("vendor_unavailable", 5.0)


async def test_failures_open_the_breaker_and_an_open_breaker_never_calls_the_vendor() -> None:
    script = Script(_unavailable())
    vendor = _vendor(script, screening_breaker_window=2, screening_burst=10)
    for _ in range(2):
        await vendor.screen("Ravi Kumar")
    seen = len(script.requests)

    answer = await vendor.screen("Ravi Kumar")

    assert answer == Deferred("circuit_open", 30.0)
    assert len(script.requests) == seen


async def test_an_attempt_that_outlasts_its_cap_is_retried_and_then_defers() -> None:
    asked: list[httpx.Request] = []

    async def never(request: httpx.Request) -> httpx.Response:
        asked.append(request)
        await asyncio.Event().wait()
        raise AssertionError

    http = httpx.AsyncClient(transport=httpx.MockTransport(never), base_url="http://vendor")
    settings = Settings(screening_attempt_cap_s=0.01, screening_retry_base_s=0)
    vendor = ScreeningVendor(
        http,
        policy=screening_policy(settings, sleep=_no_sleep),
        limiter=OutboundLimiter(5, 5, clock=FakeClock()),
        circuit_retry_after_s=30,
    )

    assert await vendor.screen("Ravi Kumar") == Deferred("vendor_unavailable", 5.0)
    assert len(asked) == 2


@pytest.mark.parametrize("status", [400, 422])
async def test_a_rejected_name_is_the_callers_mistake_and_is_not_retried(status: int) -> None:
    script = Script(
        httpx.Response(
            status, json={"error": {"code": "invalid_argument", "message": "name is empty"}}
        )
    )

    with pytest.raises(InvalidArgumentError, match="name is empty"):
        await _vendor(script).screen("Ravi Kumar")

    assert len(script.requests) == 1


async def test_rejections_are_not_vendor_failures_so_they_never_open_the_breaker() -> None:
    rejection = httpx.Response(400, json={"error": {"code": "invalid_argument", "message": "x"}})
    script = Script(rejection, rejection, rejection, rejection, httpx.Response(200, json=CLEAR))
    vendor = _vendor(script, screening_breaker_window=2, screening_burst=10)
    for _ in range(4):
        with pytest.raises(InvalidArgumentError):
            await vendor.screen("Ravi Kumar")

    assert isinstance(await vendor.screen("Ravi Kumar"), Screened)


async def test_an_answer_that_breaks_the_contract_is_an_internal_error() -> None:
    with pytest.raises(InternalError):
        await _vendor(Script(httpx.Response(200, json={"decision": "maybe"}))).screen("Ravi")


async def test_the_limiter_refuses_at_once_with_the_wait_until_a_token_is_free() -> None:
    script = Script(httpx.Response(200, json=CLEAR))
    clock = FakeClock()
    vendor = _vendor(script, clock=clock, screening_rate_per_s=2, screening_burst=2)
    await vendor.screen("a")
    await vendor.screen("b")

    third = await vendor.screen("c")

    assert third == Deferred("rate_limited", 0.5)
    assert len(script.requests) == 2  # the refused call never reached the vendor
    assert clock.sleeps == []  # and it did not wait for a token

    clock.advance(0.5)
    assert isinstance(await vendor.screen("c"), Screened)


async def test_the_limiter_never_holds_more_than_its_burst() -> None:
    script = Script(httpx.Response(200, json=CLEAR))
    clock = FakeClock()
    vendor = _vendor(script, clock=clock, screening_rate_per_s=2, screening_burst=2)
    clock.advance(3600)

    answers = [await vendor.screen(name) for name in "abc"]

    assert [type(a) for a in answers] == [Screened, Screened, Deferred]


async def test_a_refused_call_gives_its_token_back() -> None:
    script = Script(_unavailable())
    vendor = _vendor(
        script, screening_breaker_window=1, screening_rate_per_s=0.001, screening_burst=2
    )
    await vendor.screen("a")  # opens the breaker, spends one token

    assert await vendor.screen("b") == Deferred("circuit_open", 30.0)
    assert await vendor.screen("c") == Deferred("circuit_open", 30.0)  # the token came back
    assert await vendor.screen("d") == Deferred("circuit_open", 30.0)


async def test_a_full_bulkhead_defers_as_busy_without_calling_the_vendor() -> None:
    release = asyncio.Event()

    async def slow(_: httpx.Request) -> httpx.Response:
        await release.wait()
        return httpx.Response(200, json=CLEAR)

    http = httpx.AsyncClient(transport=httpx.MockTransport(slow), base_url="http://vendor")
    settings = Settings(screening_bulkhead=1)
    vendor = ScreeningVendor(
        http,
        policy=screening_policy(settings, sleep=_no_sleep),
        limiter=OutboundLimiter(5, 5, clock=FakeClock()),
        circuit_retry_after_s=30,
    )
    first = asyncio.create_task(vendor.screen("a"))
    await asyncio.sleep(0)
    await asyncio.sleep(0)

    assert await vendor.screen("b") == Deferred("busy", 1.0)

    release.set()
    assert isinstance(await first, Screened)


async def test_the_vendor_is_never_sent_core_apis_headers_or_signature() -> None:
    script = Script(httpx.Response(200, json=CLEAR))
    token = CURRENT.set(Deadline.after(3.0))
    try:
        await _vendor(script).screen("Ravi Kumar")
    finally:
        CURRENT.reset(token)

    [request] = script.requests
    names = {name.lower() for name in request.headers}
    assert names.isdisjoint({DEADLINE_HEADER.lower(), "x-kosha-actor", "x-kosha-signature"})
    assert not any(name.startswith("x-kosha") for name in names)
    assert not any(name.startswith("x-request") for name in names)


async def test_a_spent_budget_asks_the_vendor_nothing() -> None:
    script = Script(httpx.Response(200, json=CLEAR))
    token = CURRENT.set(Deadline.after(-1.0))
    try:
        with pytest.raises(DeadlineExceededError):
            await _vendor(script).screen("Ravi Kumar")
    finally:
        CURRENT.reset(token)

    assert script.requests == []


async def test_a_spent_budget_does_not_burn_a_token() -> None:
    script = Script(httpx.Response(200, json=CLEAR))
    vendor = _vendor(script, screening_rate_per_s=0.001, screening_burst=1)
    token = CURRENT.set(Deadline.after(-1.0))
    try:
        with pytest.raises(DeadlineExceededError):
            await vendor.screen("a")
    finally:
        CURRENT.reset(token)

    assert isinstance(await vendor.screen("a"), Screened)


async def test_a_retry_that_cannot_finish_in_the_budget_is_not_started() -> None:
    script = Script(_unavailable(), httpx.Response(200, json=CLEAR))
    token = CURRENT.set(Deadline.after(1.0))  # a second attempt of up to 1.5 s cannot fit
    try:
        answer = await _vendor(script).screen("Ravi Kumar")
    finally:
        CURRENT.reset(token)

    assert answer == Deferred("vendor_unavailable", 1.0)
    assert len(script.requests) == 1


async def test_latency_appears_once_the_vendor_has_answered() -> None:
    vendor = _vendor(Script(httpx.Response(200, json=CLEAR)))
    assert vendor.latency_ms() is None

    await vendor.screen("Ravi Kumar")

    latency = vendor.latency_ms()
    assert latency is not None
    assert latency >= 0


async def test_the_breaker_is_reachable_for_health() -> None:
    assert _vendor(Script(_unavailable())).breaker.state is BreakerState.CLOSED
