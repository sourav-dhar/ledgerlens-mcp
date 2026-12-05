"""Whatever the budget, the attempt cap and what core-api answers to each attempt, the breaker
records what the call showed about core-api: the last answer that said anything about it. A
504 the caller's budget caused says nothing, so a short budget alone never opens the breaker,
and an attempt the budget cut short never erases a failure an earlier attempt showed.

The 504 rule itself is pinned at its boundaries by the explicit tests; this checks how it
composes with retries, the start floor, the retry deadline check and the breaker, for any cap.
"""

import httpx
import pytest
from fake_time import FakeClock
from hypothesis import assume, given, settings
from hypothesis import strategies as st
from pydantic import BaseModel
from signed import TEST_KEY

from kosha_domain.signing import Principal
from kosha_domain.vocabulary import Classification
from kosha_resilience import BreakerState, Deadline
from mcp_gateway.clients.core_api import CoreApi
from mcp_gateway.deadline import CORE_API_STATEMENT_CAP_S, CURRENT, START_FLOOR_S
from mcp_gateway.errors import DependencyUnavailableError, GatewayError
from mcp_gateway.resilience import core_api_policies
from mcp_gateway.settings import Settings

pytestmark = pytest.mark.anyio

STAFF = Principal(actor="staff-0042", kb_ceiling=Classification.INTERNAL)
ATTEMPTS = 3


class Thing(BaseModel):
    thing_id: str


class NewThing(BaseModel):
    name: str


# status, and the time left when it arrives, as seconds beyond the attempt cap: drawn this way
# so that a retry often starts in the narrow band where its 504 is the budget's doing
ANSWER = st.tuples(st.sampled_from([200, 429, 500, 503, 504]), st.floats(-0.5, 1.0))


@settings(max_examples=1000, deadline=None, database=None)
@given(
    write=st.booleans(),
    cap_s=st.one_of(st.sampled_from([2.0, 4.0]), st.floats(0.5, 4.0)),  # the defaults, or any
    spare_s=st.floats(-0.5, 4.0),  # the budget beyond one attempt cap
    answers=st.lists(ANSWER, min_size=ATTEMPTS, max_size=ATTEMPTS),
)
async def test_the_breaker_records_what_the_call_showed_about_core_api(
    write: bool, cap_s: float, spare_s: float, answers: list[tuple[int, float]]
) -> None:
    clock = FakeClock()
    deadline = Deadline.after(max(0.45, cap_s + spare_s), clock=clock)
    asked: list[tuple[int, float]] = []  # each answer, with the time left when it was asked

    def core_api(_: httpx.Request) -> httpx.Response:
        status, leaves_s = answers[len(asked)]
        left = deadline.remaining()
        asked.append((status, left))
        limit_s = min(left - 0.1, cap_s)  # the attempt's own time limit: answer inside it
        clock.advance(min(max(0.0, left - (cap_s + leaves_s)), 0.99 * limit_s))
        body = {"thing_id": "t1"} if status == 200 else {"error": {"code": "x", "message": "y"}}
        return httpx.Response(status, json=body)

    policies = core_api_policies(
        Settings.model_validate(
            {
                "core_api_read_attempt_cap_s": cap_s,
                "core_api_write_attempt_cap_s": cap_s,
                "core_api_read_attempts": ATTEMPTS,
                "core_api_write_attempts": ATTEMPTS,
                "core_api_retry_base_s": 0.0,
                "core_api_breaker_window": 1,  # one recorded failure opens it
                "core_api_breaker_failure_threshold": 0.5,
            }
        ),
        sleep=clock.sleep,
    )
    http = httpx.AsyncClient(transport=httpx.MockTransport(core_api), base_url="http://core-api")
    api = CoreApi(http, signing_key=TEST_KEY.encode(), reads=policies.reads, writes=policies.writes)
    token = CURRENT.set(deadline)
    try:
        if write:
            await api.post(STAFF, "/v1/things", NewThing(name="lamp"), Thing, idempotency_key="k")
        else:
            await api.get(STAFF, "/v1/things/t1", Thing)
    except GatewayError:
        pass
    finally:
        CURRENT.reset(token)

    def showed(status: int, left_s: float) -> bool | None:
        """What one answer showed: True core-api failed, False it is healthy, None nothing."""
        if status != 504:
            return status >= 500
        longest_s = min(cap_s, CORE_API_STATEMENT_CAP_S)  # the most core-api would let it run
        assume(abs(left_s - START_FLOOR_S - longest_s) > 1e-9)  # not exactly on the boundary
        return None if left_s - START_FLOOR_S < longest_s else True

    evidence = [said for said in (showed(*a) for a in asked) if said is not None]
    failed = bool(evidence) and evidence[-1]
    assert (policies.breaker.state is BreakerState.OPEN) is failed


async def test_it_is_the_latest_failure_the_call_showed_that_the_breaker_records() -> None:
    # 503 (core-api failed), 429 (it is limiting us: healthy), then a 504 the budget caused.
    # What the call showed last is the 429, so the breaker records a healthy answer; keeping the
    # first failure (the 503) instead would open it.
    clock = FakeClock()
    answers = iter([(503, 0.15), (429, 0.17), (504, 0.0)])

    def core_api(_: httpx.Request) -> httpx.Response:
        status, spent_s = next(answers)
        clock.advance(spent_s)
        return httpx.Response(status, json={"error": {"code": "x", "message": "y"}})

    policies = core_api_policies(
        Settings.model_validate(
            {
                "core_api_read_attempt_cap_s": 0.04,
                "core_api_read_attempts": 3,
                "core_api_retry_base_s": 0.0,
                "core_api_breaker_window": 1,
                "core_api_breaker_failure_threshold": 0.5,
            }
        ),
        sleep=clock.sleep,
    )
    http = httpx.AsyncClient(transport=httpx.MockTransport(core_api), base_url="http://core-api")
    api = CoreApi(http, signing_key=TEST_KEY.encode(), reads=policies.reads, writes=policies.writes)
    # 0.6 s: after the first two answers 0.28 s is left, so the third attempt is sent (the floor
    # is 0.25 s) and leaves core-api 0.03 s, less than the 0.04 s a read is allowed.
    token = CURRENT.set(Deadline.after(0.6, clock=clock))
    try:
        with pytest.raises(DependencyUnavailableError):  # the 429, mapped
            await api.get(STAFF, "/v1/things/t1", Thing)
    finally:
        CURRENT.reset(token)

    assert policies.breaker.state is BreakerState.CLOSED
