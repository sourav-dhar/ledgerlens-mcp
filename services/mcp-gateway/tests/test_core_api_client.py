"""The gateway's client for core-api: signed requests, mapped errors, same-key retries.

Signing is proven against the real core-api app (ADR 0013): without a database it answers
a correctly signed request with `503`, and anything it cannot verify with `401`. Failures
the app cannot produce without a database are scripted with `httpx.MockTransport`.
"""

import asyncio
import json
from collections.abc import AsyncIterator, Awaitable, Callable
from uuid import uuid4

import httpx
import pytest
from fake_time import FakeClock
from fastapi import FastAPI
from pydantic import BaseModel, SecretStr, ValidationError
from signed import TEST_KEY

from core_api.app import create_app
from core_api.settings import Settings as CoreApiSettings
from kosha_domain.ids import IdPrefix, new_id
from kosha_domain.signing import ACTOR, KB_CEILING, SIGNATURE, Principal
from kosha_domain.vocabulary import Classification
from kosha_resilience import BreakerState, Deadline
from mcp_gateway.clients.core_api import CORE_API, CoreApi
from mcp_gateway.deadline import CORE_API_STATEMENT_CAP_S, CURRENT
from mcp_gateway.errors import (
    ConflictError,
    DeadlineExceededError,
    DependencyUnavailableError,
    GatewayError,
    InternalError,
    InvalidArgumentError,
    NotFoundError,
    OverloadedError,
)
from mcp_gateway.resilience import CoreApiPolicies, core_api_policies
from mcp_gateway.settings import Settings

pytestmark = pytest.mark.anyio

STAFF = Principal(actor="staff-0042", kb_ceiling=Classification.INTERNAL)
KEY = TEST_KEY.encode()


class Thing(BaseModel):
    thing_id: str


class NewThing(BaseModel):
    name: str


type Handler = Callable[[httpx.Request], httpx.Response]


async def _no_sleep(_: float) -> None:
    """Retries do not wait in these tests."""


class Sleeps:
    """Records the pauses retries ask for, without waiting for them."""

    def __init__(self) -> None:
        self.seconds: list[float] = []

    async def __call__(self, seconds: float) -> None:
        self.seconds.append(seconds)


def _policies(
    attempts: int | None = 2,
    sleep: Callable[[float], Awaitable[None]] = _no_sleep,
    **settings: float,
) -> CoreApiPolicies:
    configured: dict[str, float] = dict(settings)
    if attempts is not None:
        configured |= {"core_api_read_attempts": attempts, "core_api_write_attempts": attempts}
    return core_api_policies(Settings.model_validate(configured), sleep=sleep)


def _client(http: httpx.AsyncClient, policies: CoreApiPolicies, *, key: bytes = KEY) -> CoreApi:
    return CoreApi(http, signing_key=key, reads=policies.reads, writes=policies.writes)


def _api(
    handler: Handler,
    *,
    key: bytes = KEY,
    attempts: int | None = 2,
    sleep: Callable[[float], Awaitable[None]] = _no_sleep,
    **settings: float,
) -> CoreApi:
    http = httpx.AsyncClient(transport=httpx.MockTransport(handler), base_url="http://core-api")
    return _client(http, _policies(attempts, sleep, **settings), key=key)


def _error(status: int, code: str, message: str = "said core-api") -> httpx.Response:
    headers = {"Retry-After": "1"} if status == 503 else {}
    return httpx.Response(
        status, json={"error": {"code": code, "message": message}}, headers=headers
    )


class Script:
    """A transport that answers from a list, one response per request, and keeps them."""

    def __init__(self, *outcomes: httpx.Response | Exception) -> None:
        self._outcomes = list(outcomes)
        self.requests: list[httpx.Request] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        outcome = self._outcomes.pop(0) if len(self._outcomes) > 1 else self._outcomes[0]
        if isinstance(outcome, Exception):
            raise outcome
        return outcome


# --------------------------------------------------------------- against the real core-api


@pytest.fixture
async def core_app() -> AsyncIterator[FastAPI]:
    """core-api without a database: a request it can verify reaches the handler, then 503."""
    app = create_app(CoreApiSettings(internal_signing_keys=SecretStr(TEST_KEY)))
    async with app.router.lifespan_context(app):
        yield app


def _real(app: FastAPI, *, key: bytes = KEY) -> CoreApi:
    http = httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://core-api")
    return _client(http, _policies(), key=key)


async def test_core_api_verifies_the_signature(core_app: FastAPI) -> None:
    api = _real(core_app)

    with pytest.raises(DependencyUnavailableError) as raised:
        await api.get(STAFF, f"/v1/customers/{new_id(IdPrefix.CUSTOMER)}", Thing)

    assert (raised.value.dependency, raised.value.retry_after_s) == (CORE_API, 1.0)


async def test_the_final_encoded_query_is_what_gets_signed(core_app: FastAPI) -> None:
    api = _real(core_app)

    with pytest.raises(DependencyUnavailableError):
        await api.get(STAFF, "/v1/customers", Thing, params={"name": "Zoë D'Souza & co"})


async def test_a_signature_core_api_rejects_is_internal_not_the_callers_fault(
    core_app: FastAPI,
) -> None:
    api = _real(core_app, key=b"another-key-that-core-api-never-saw!")

    with pytest.raises(InternalError):
        await api.get(STAFF, f"/v1/customers/{new_id(IdPrefix.CUSTOMER)}", Thing)


async def test_core_apis_own_validation_message_reaches_the_caller(core_app: FastAPI) -> None:
    api = _real(core_app)

    with pytest.raises(InvalidArgumentError) as raised:
        await api.get(STAFF, "/v1/customers/cus_123", Thing)

    assert "cus_<ULID>" in raised.value.message


# --------------------------------------------------------------- the request on the wire


async def test_the_principal_and_its_ceiling_are_signed_into_the_request() -> None:
    script = Script(httpx.Response(200, json={"thing_id": "t1"}))

    thing = await _api(script).get(STAFF, "/v1/things/t1", Thing)

    assert thing == Thing(thing_id="t1")
    [request] = script.requests
    assert (request.headers[ACTOR], request.headers[KB_CEILING]) == ("staff-0042", "internal")
    assert request.headers[SIGNATURE].startswith("v1=")


async def test_a_write_sends_its_body_and_idempotency_key() -> None:
    script = Script(httpx.Response(201, json={"thing_id": "t1"}))
    key = str(uuid4())

    written = await _api(script).post(
        STAFF, "/v1/things", NewThing(name="lamp"), Thing, idempotency_key=key
    )

    assert (written.value, written.replayed) == (Thing(thing_id="t1"), False)
    [request] = script.requests
    assert request.headers["Idempotency-Key"] == key
    assert json.loads(request.content) == {"name": "lamp"}


async def test_a_replayed_write_says_so() -> None:
    replay = httpx.Response(200, json={"thing_id": "t1"}, headers={"Idempotent-Replayed": "true"})

    written = await _api(Script(replay)).post(
        STAFF, "/v1/things", NewThing(name="lamp"), Thing, idempotency_key="k"
    )

    assert written.replayed


# --------------------------------------------------------------- error mapping


@pytest.mark.parametrize(
    ("response", "raised"),
    [
        (_error(400, "invalid_argument"), InvalidArgumentError),
        (httpx.Response(422, json={"detail": [{"loc": ["query", "limit"]}]}), InvalidArgumentError),
        (_error(404, "not_found"), NotFoundError),
        (_error(409, "conflict"), ConflictError),
        (_error(401, "unauthenticated"), InternalError),
        (_error(503, "unavailable"), DependencyUnavailableError),
        (_error(504, "deadline_exceeded"), DeadlineExceededError),
        (httpx.Response(500, text="Internal Server Error"), DependencyUnavailableError),
        (httpx.Response(502, text="<html>bad gateway</html>"), DependencyUnavailableError),
    ],
)
async def test_core_api_failures_map_to_the_gateway_taxonomy(
    response: httpx.Response, raised: type[GatewayError]
) -> None:
    with pytest.raises(raised):
        await _api(Script(response)).get(STAFF, "/v1/things/t1", Thing)


@pytest.mark.parametrize(
    ("status", "code", "raised"),
    [(400, "invalid_argument", InvalidArgumentError), (404, "not_found", NotFoundError)],
)
async def test_caller_errors_keep_core_apis_message(
    status: int, code: str, raised: type[GatewayError]
) -> None:
    with pytest.raises(raised) as caught:
        await _api(Script(_error(status, code, "thing t1 not found"))).get(
            STAFF, "/v1/things/t1", Thing
        )

    assert caught.value.message == "thing t1 not found"


async def test_upstream_bodies_never_reach_the_caller() -> None:
    script = Script(httpx.Response(500, text="psycopg.errors.UndefinedColumn: pan_token"))

    with pytest.raises(DependencyUnavailableError) as raised:
        await _api(script).get(STAFF, "/v1/things/t1", Thing)

    assert "pan_token" not in raised.value.message


@pytest.mark.parametrize(
    ("exc", "raised"),
    [
        (httpx.ConnectError("refused"), DependencyUnavailableError),
        (httpx.ConnectTimeout("slow to connect"), DependencyUnavailableError),
        (httpx.ReadTimeout("slow to answer"), DeadlineExceededError),
        (httpx.RemoteProtocolError("dropped"), DependencyUnavailableError),
    ],
)
async def test_transport_failures_map_to_the_gateway_taxonomy(
    exc: Exception, raised: type[GatewayError]
) -> None:
    with pytest.raises(raised):
        await _api(Script(exc)).get(STAFF, "/v1/things/t1", Thing)


async def test_a_response_that_breaks_the_contract_is_internal() -> None:
    script = Script(httpx.Response(200, json={"unexpected": True}))

    with pytest.raises(InternalError):
        await _api(script).get(STAFF, "/v1/things/t1", Thing)


# --------------------------------------------------------------- retries


@pytest.mark.parametrize(
    "first",
    [_error(503, "unavailable"), _error(504, "deadline_exceeded"), httpx.ConnectError("refused")],
)
async def test_a_read_is_retried_once_after_a_transient_failure(
    first: httpx.Response | Exception,
) -> None:
    script = Script(first, httpx.Response(200, json={"thing_id": "t1"}))

    thing = await _api(script).get(STAFF, "/v1/things/t1", Thing)

    assert thing == Thing(thing_id="t1")
    assert len(script.requests) == 2


async def test_a_lost_write_response_is_retried_with_the_same_key_and_replays() -> None:
    script = Script(
        httpx.ReadTimeout("committed, but the answer was lost"),
        httpx.Response(200, json={"thing_id": "t1"}, headers={"Idempotent-Replayed": "true"}),
    )

    written = await _api(script).post(
        STAFF, "/v1/things", NewThing(name="lamp"), Thing, idempotency_key="key-1"
    )

    assert written.replayed
    first, second = script.requests
    assert first.headers["Idempotency-Key"] == second.headers["Idempotency-Key"] == "key-1"
    assert first.content == second.content


async def test_attempts_are_capped() -> None:
    script = Script(_error(503, "unavailable"))

    with pytest.raises(DependencyUnavailableError):
        await _api(script, attempts=2).get(STAFF, "/v1/things/t1", Thing)

    assert len(script.requests) == 2


@pytest.mark.parametrize(
    "response",
    [
        _error(400, "invalid_argument"),
        _error(404, "not_found"),
        _error(409, "conflict"),
        _error(401, "unauthenticated"),
        httpx.Response(500, text="boom"),
    ],
)
async def test_answers_that_would_not_change_are_not_retried(response: httpx.Response) -> None:
    script = Script(response)

    with pytest.raises(GatewayError):
        await _api(script).get(STAFF, "/v1/things/t1", Thing)

    assert len(script.requests) == 1


# --------------------------------------------------------------- request details


async def test_query_parameters_drop_unset_values_and_repeat_lists() -> None:
    script = Script(httpx.Response(200, json={"thing_id": "t1"}))

    await _api(script).get(
        STAFF,
        "/v1/things",
        Thing,
        params={"status": ["posted", "held"], "flagged": True, "limit": 5, "text": None},
    )

    [request] = script.requests
    assert request.url.query == b"status=posted&status=held&flagged=true&limit=5"


async def test_a_post_keyed_by_its_body_sends_no_idempotency_header() -> None:
    script = Script(httpx.Response(201, json={"thing_id": "t1"}))

    await _api(script).post(STAFF, "/v1/audit", NewThing(name="call"), Thing)

    [request] = script.requests
    assert "Idempotency-Key" not in request.headers


@pytest.mark.parametrize("retry_after", [None, "soon"])
async def test_an_unusable_retry_after_is_left_out(retry_after: str | None) -> None:
    headers = {} if retry_after is None else {"Retry-After": retry_after}
    unavailable = httpx.Response(503, json={"error": {"code": "unavailable"}}, headers=headers)

    with pytest.raises(DependencyUnavailableError) as raised:
        await _api(Script(unavailable), attempts=1).get(STAFF, "/v1/things/t1", Thing)

    assert raised.value.retry_after_s is None


def test_at_least_one_attempt_is_required() -> None:
    with pytest.raises(ValidationError):
        Settings.model_validate({"core_api_read_attempts": 0})


# --------------------------------------------------------------- the policy around the calls


async def test_reads_try_three_times_and_writes_twice_by_default() -> None:
    reads = Script(_error(503, "unavailable"))
    writes = Script(_error(503, "unavailable"))

    with pytest.raises(DependencyUnavailableError):
        await _api(reads, attempts=None).get(STAFF, "/v1/things/t1", Thing)
    with pytest.raises(DependencyUnavailableError):
        await _api(writes, attempts=None).post(
            STAFF, "/v1/things", NewThing(name="lamp"), Thing, idempotency_key="key-1"
        )

    assert (len(reads.requests), len(writes.requests)) == (3, 2)


async def test_an_open_breaker_stops_requests_for_reads_and_writes_alike() -> None:
    script = Script(_error(503, "unavailable"))
    api = _api(
        script, attempts=1, core_api_breaker_window=4, core_api_breaker_failure_threshold=0.5
    )
    for _ in range(4):
        with pytest.raises(DependencyUnavailableError):
            await api.get(STAFF, "/v1/things/t1", Thing)
    assert len(script.requests) == 4

    with pytest.raises(DependencyUnavailableError) as read:
        await api.get(STAFF, "/v1/things/t1", Thing)
    with pytest.raises(DependencyUnavailableError) as write:
        await api.post(STAFF, "/v1/things", NewThing(name="lamp"), Thing, idempotency_key="k")

    assert len(script.requests) == 4  # neither reached core-api
    assert read.value.dependency == write.value.dependency == CORE_API


async def test_a_callers_mistake_never_opens_the_breaker() -> None:
    script = Script(_error(404, "not_found"))
    api = _api(
        script, attempts=1, core_api_breaker_window=4, core_api_breaker_failure_threshold=0.5
    )

    for _ in range(8):
        with pytest.raises(NotFoundError):
            await api.get(STAFF, "/v1/things/t1", Thing)

    assert len(script.requests) == 8


async def test_a_full_bulkhead_is_overloaded_and_never_reaches_core_api() -> None:
    gate = asyncio.Event()
    seen = 0

    async def slow(request: httpx.Request) -> httpx.Response:
        nonlocal seen
        seen += 1
        await gate.wait()
        return httpx.Response(200, json={"thing_id": "t1"})

    http = httpx.AsyncClient(transport=httpx.MockTransport(slow), base_url="http://core-api")
    api = _client(http, _policies(core_api_read_bulkhead=1))
    first = asyncio.create_task(api.get(STAFF, "/v1/things/t1", Thing))
    await asyncio.sleep(0)
    await asyncio.sleep(0)

    with pytest.raises(OverloadedError) as raised:
        await api.get(STAFF, "/v1/things/t1", Thing)
    assert raised.value.dependency == CORE_API
    assert seen == 1

    gate.set()
    assert await first == Thing(thing_id="t1")


async def test_a_429_is_retried_after_the_pause_core_api_asked_for() -> None:
    sleeps = Sleeps()
    limited = httpx.Response(
        429,
        json={"error": {"code": "rate_limited", "message": "slow down"}},
        headers={"Retry-After": "2"},
    )
    script = Script(limited, httpx.Response(200, json={"thing_id": "t1"}))

    thing = await _api(script, sleep=sleeps).get(STAFF, "/v1/things/t1", Thing)

    assert thing == Thing(thing_id="t1")
    assert sleeps.seconds == [2.0]  # the jitter would have drawn at most 0.2 s


async def test_a_429_that_persists_reaches_the_caller_as_unavailable_with_the_wait() -> None:
    limited = httpx.Response(
        429, json={"error": {"code": "rate_limited"}}, headers={"Retry-After": "3"}
    )

    with pytest.raises(DependencyUnavailableError) as raised:
        await _api(Script(limited), attempts=1).get(STAFF, "/v1/things/t1", Thing)

    assert (raised.value.dependency, raised.value.retry_after_s) == (CORE_API, 3.0)


# --------------------------------------------------------------- latency, for get_service_health


def _timed(durations_s: list[float]) -> CoreApi:
    """A client whose requests take the given times on a clock the handler moves by hand."""
    now = 1000.0
    pending = list(durations_s)

    def clock() -> float:
        return now

    def handler(_: httpx.Request) -> httpx.Response:
        nonlocal now
        now += pending.pop(0)
        return httpx.Response(200, json={"thing_id": "t1"})

    http = httpx.AsyncClient(transport=httpx.MockTransport(handler), base_url="http://core-api")
    policies = _policies()
    return CoreApi(
        http, signing_key=KEY, reads=policies.reads, writes=policies.writes, monotonic=clock
    )


async def test_latency_is_the_median_of_the_latest_successful_attempts() -> None:
    api = _timed([0.1, 0.3, 0.2])
    assert api.latency_ms() is None

    for _ in range(3):
        await api.get(STAFF, "/v1/things/t1", Thing)

    assert api.latency_ms() == 200


async def test_an_attempt_that_failed_says_nothing_about_how_fast_core_api_is() -> None:
    api = _api(Script(_error(503, "unavailable")), attempts=1)

    with pytest.raises(DependencyUnavailableError):
        await api.get(STAFF, "/v1/things/t1", Thing)

    assert api.latency_ms() is None


# --------------------------------------------------------------- the budget left for the next hop


async def _get_with(api: CoreApi, deadline: Deadline) -> Thing:
    token = CURRENT.set(deadline)
    try:
        return await api.get(STAFF, "/v1/things/t1", Thing)
    finally:
        CURRENT.reset(token)


@pytest.mark.parametrize("remaining_s", [0.0, 0.1, 0.2, 0.249, 0.25])
async def test_no_request_is_sent_without_room_for_both_hops_margins(remaining_s: float) -> None:
    # The gateway takes 150 ms off what it tells core-api and core-api keeps 100 ms more, so a
    # request sent with 250 ms or less left is one core-api is bound to refuse.
    script = Script(_error(504, "deadline_exceeded"))  # what core-api would answer, if asked
    policies = _policies(core_api_breaker_window=1, core_api_breaker_failure_threshold=0.5)
    http = httpx.AsyncClient(transport=httpx.MockTransport(script), base_url="http://core-api")
    api = _client(http, policies)

    with pytest.raises(DeadlineExceededError):
        await _get_with(api, Deadline.after(remaining_s, clock=FakeClock()))

    assert script.requests == []
    # Never an outcome of core-api: had that 504 been counted, a window of one would be open.
    assert policies.breaker.state is BreakerState.CLOSED


async def test_an_attempt_that_would_start_inside_the_floor_is_not_sent_either() -> None:
    # A first attempt that is slow leaves a retry less than the floor to run in; with a small
    # attempt cap the retrier's own rule (pause + cap must fit) lets it start anyway.
    clock = FakeClock()

    requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        clock.advance(0.4)  # the attempt takes most of what was left
        return _error(503, "unavailable")

    api = _api(handler, attempts=3, core_api_retry_base_s=0, core_api_read_attempt_cap_s=0.04)

    with pytest.raises(DependencyUnavailableError):  # the first attempt's failure is kept
        await _get_with(api, Deadline.after(0.6, clock=clock))

    assert len(requests) == 1  # the retry would have had 0.2 s left: under the floor


async def test_a_request_just_above_the_floor_is_sent() -> None:
    script = Script(httpx.Response(200, json={"thing_id": "t1"}))

    await _get_with(_api(script), Deadline.after(0.26, clock=FakeClock()))

    assert len(script.requests) == 1


async def test_a_request_with_room_for_both_margins_goes_out_with_what_core_api_can_use() -> None:
    clock = FakeClock()
    script = Script(httpx.Response(200, json={"thing_id": "t1"}))

    await _get_with(_api(script), Deadline.after(0.3, clock=clock))

    [request] = script.requests
    told = Deadline.from_header(request.headers["X-Request-Deadline"], clock=clock)
    assert told is not None
    assert told.remaining() == pytest.approx(0.15)  # core-api then keeps its own 100 ms


async def test_a_budget_spent_between_attempts_keeps_the_failure_before_it() -> None:
    clock = FakeClock()
    ate_the_budget = 0

    def slow_then_unavailable(_: httpx.Request) -> httpx.Response:
        nonlocal ate_the_budget
        ate_the_budget += 1
        clock.advance(0.55)  # the attempt takes almost everything that was left
        return _error(503, "unavailable")

    api = _api(
        slow_then_unavailable,
        attempts=3,
        core_api_retry_base_s=0,
        core_api_read_attempt_cap_s=0.04,
    )

    with pytest.raises(DependencyUnavailableError):  # the retry finds 50 ms left: nothing to start
        await _get_with(api, Deadline.after(0.6, clock=clock))

    assert ate_the_budget == 1


async def _breaker_after_a_504(budget_s: float, *, write: bool = False) -> BreakerState:
    script = Script(_error(504, "deadline_exceeded"))  # what core-api sends when its time is up
    policies = _policies(
        attempts=1, core_api_breaker_window=1, core_api_breaker_failure_threshold=0.5
    )
    http = httpx.AsyncClient(transport=httpx.MockTransport(script), base_url="http://core-api")
    api = _client(http, policies)

    async def ask() -> object:
        if write:
            return await api.post(
                STAFF, "/v1/things", NewThing(name="lamp"), Thing, idempotency_key="k"
            )
        return await api.get(STAFF, "/v1/things/t1", Thing)

    token = CURRENT.set(Deadline.after(budget_s, clock=FakeClock()))
    try:
        with pytest.raises(DeadlineExceededError):
            await ask()
    finally:
        CURRENT.reset(token)
    return policies.breaker.state


@pytest.mark.parametrize(
    ("budget_s", "write", "counted"),
    [
        (0.5, False, False),  # 0.25 s for core-api, far under a 2 s read
        (2.2, False, False),  # 1.95 s: still under the 2 s a read is allowed
        (2.3, False, True),  # 2.05 s: core-api had all the time a read is meant to need
        (10.0, False, True),
        (3.0, True, False),  # 2.75 s: under core-api's own 3 s statement cap
        (3.3, True, True),  # 3.05 s: core-api's statement cap, not the budget, ended it
        (4.0, True, True),
    ],
)
async def test_a_504_counts_only_when_core_api_had_all_the_time_it_is_given(
    budget_s: float, write: bool, counted: bool
) -> None:
    state = await _breaker_after_a_504(budget_s, write=write)

    assert (state is BreakerState.OPEN) is counted


def test_the_statement_cap_the_gateway_assumes_is_core_apis_own() -> None:
    assert CoreApiSettings().db_statement_timeout_ms / 1000 == CORE_API_STATEMENT_CAP_S
