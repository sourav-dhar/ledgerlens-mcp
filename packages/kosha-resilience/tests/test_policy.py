import asyncio

import pytest
from fake_time import FakeClock

from kosha_resilience.breaker import BreakerState, CircuitBreaker
from kosha_resilience.bulkhead import Bulkhead
from kosha_resilience.deadline import Deadline
from kosha_resilience.errors import AttemptTimeout, BulkheadFull, CircuitOpen, DeadlineExceeded
from kosha_resilience.policy import Policy
from kosha_resilience.retry import Retrier, Retry, RetryBudget

pytestmark = pytest.mark.anyio


class Unavailable(Exception):  # noqa: N818 (a stand-in for a downstream's 503)
    pass


def transient(exc: Exception) -> Retry | None:
    return Retry() if isinstance(exc, Unavailable) else None


class Scripted:
    """A downstream that answers with each outcome in turn; an exception is raised."""

    def __init__(self, *outcomes: str | Exception) -> None:
        self._outcomes = list(outcomes)
        self.calls = 0

    async def __call__(self) -> str:
        outcome = self._outcomes[self.calls]
        self.calls += 1
        if isinstance(outcome, Exception):
            raise outcome
        return outcome


def policy(
    clock: FakeClock,
    *,
    window: int = 4,
    limit: int = 4,
    max_attempts: int = 2,
) -> Policy:
    return Policy(
        bulkhead=Bulkhead("core-api", limit=limit),
        breaker=CircuitBreaker(
            "core-api",
            window=window,
            failure_threshold=0.5,
            open_for_s=15.0,
            clock=clock,
            is_failure=lambda exc: isinstance(exc, Unavailable),
        ),
        retrier=Retrier(
            max_attempts=max_attempts,
            attempt_cap_s=2.0,
            budget=RetryBudget(initial_retries=10),
            sleep=clock.sleep,
        ),
    )


async def test_a_healthy_call_passes_through_every_layer() -> None:
    result = await policy(FakeClock()).execute(Scripted("ok"), classify=transient)

    assert result == "ok"


async def _exhaust(guarded: Policy, calls: int) -> None:
    for _ in range(calls):
        with pytest.raises(Unavailable):
            await guarded.execute(Scripted(Unavailable(), Unavailable()), classify=transient)


async def test_a_call_that_used_all_its_attempts_counts_once_toward_the_failure_rate() -> None:
    clock = FakeClock()
    guarded = policy(clock, window=4, max_attempts=2)
    breaker = guarded.breaker

    await _exhaust(guarded, 2)  # four failed attempts, but two failed calls of a window of four
    assert breaker.state is BreakerState.CLOSED

    await _exhaust(guarded, 2)
    assert breaker.state is BreakerState.OPEN


async def test_a_call_that_succeeded_on_a_retry_counts_as_one_success() -> None:
    clock = FakeClock()
    guarded = policy(clock, window=2, max_attempts=2)
    breaker = guarded.breaker

    for _ in range(2):
        assert await guarded.execute(Scripted(Unavailable(), "ok"), classify=transient) == "ok"

    assert breaker.state is BreakerState.CLOSED  # per attempt it would have been half failures


async def _occupy(guarded: Policy) -> tuple[asyncio.Event, asyncio.Task[str]]:
    """Hold the only bulkhead slot with a call that waits for the returned event."""
    gate = asyncio.Event()

    async def slow() -> str:
        await gate.wait()
        return "ok"

    task = asyncio.create_task(guarded.execute(slow, classify=transient))
    await asyncio.sleep(0)
    assert guarded.bulkhead.in_flight == guarded.bulkhead.limit
    return gate, task


async def test_a_spent_budget_is_reported_before_any_other_layer_is_asked() -> None:
    clock = FakeClock()
    guarded = policy(clock, limit=1)
    gate, holder = await _occupy(guarded)
    deadline = Deadline.after(1.0, clock=clock)
    clock.advance(1.0)
    downstream = Scripted("ok")

    with pytest.raises(DeadlineExceeded):  # not BulkheadFull, though the only slot is taken
        await guarded.execute(downstream, classify=transient, deadline=deadline)

    assert downstream.calls == 0
    gate.set()
    await holder


async def test_the_bulkhead_is_outside_the_breaker() -> None:
    clock = FakeClock()
    guarded = policy(clock, window=2, limit=1)
    gate, holder = await _occupy(guarded)

    async def failing() -> str:
        raise Unavailable

    for _ in range(2):  # trip the breaker directly: the policy has no free slot to do it through
        with pytest.raises(Unavailable):
            await guarded.breaker.call(failing)
    assert guarded.breaker.state is BreakerState.OPEN

    with pytest.raises(BulkheadFull):  # both layers would refuse; the outer one speaks
        await guarded.execute(Scripted("ok"), classify=transient)

    gate.set()
    await holder


async def test_an_open_breaker_refuses_without_calling_and_gives_back_the_slot() -> None:
    clock = FakeClock()
    guarded = policy(clock, window=2)
    await _exhaust(guarded, 2)
    downstream = Scripted("ok")

    with pytest.raises(CircuitOpen):
        await guarded.execute(downstream, classify=transient)

    assert downstream.calls == 0
    assert guarded.bulkhead.in_flight == 0


def _timeout_counting_policy(clock: FakeClock, *, attempt_cap_s: float) -> Policy:
    """As the gateway's clients are built: an attempt that times out is a failure."""
    return Policy(
        bulkhead=Bulkhead("core-api", limit=4),
        breaker=CircuitBreaker(
            "core-api",
            window=2,
            failure_threshold=0.5,
            open_for_s=15.0,
            clock=clock,
            is_failure=lambda exc: isinstance(exc, AttemptTimeout),
        ),
        retrier=Retrier(max_attempts=1, attempt_cap_s=attempt_cap_s, sleep=clock.sleep),
    )


async def _hangs() -> str:
    await asyncio.sleep(3600)
    return "never"


async def test_timeouts_a_short_budget_caused_never_open_the_breaker() -> None:
    clock = FakeClock()
    guarded = _timeout_counting_policy(clock, attempt_cap_s=3600.0)

    for _ in range(4):  # a healthy-but-slow dependency and callers with 20 ms to spare
        with pytest.raises(DeadlineExceeded):
            await guarded.execute(
                _hangs, classify=transient, deadline=Deadline.after(0.12, clock=clock)
            )

    assert guarded.breaker.state is BreakerState.CLOSED


async def test_timeouts_the_attempt_cap_caused_still_open_it() -> None:
    clock = FakeClock()
    guarded = _timeout_counting_policy(clock, attempt_cap_s=0.02)

    for _ in range(2):  # the same slowness with all the budget in the world: the dependency
        with pytest.raises(AttemptTimeout):
            await guarded.execute(
                _hangs, classify=transient, deadline=Deadline.after(10.0, clock=clock)
            )

    assert guarded.breaker.state is BreakerState.OPEN


def test_a_policy_says_how_long_one_attempt_may_take_when_the_budget_does_not_shorten_it() -> None:
    assert policy(FakeClock()).attempt_cap_s == 2.0


async def test_the_breaker_hears_of_a_failure_that_a_budget_limited_retry_followed() -> None:
    clock = FakeClock()
    guarded = Policy(
        bulkhead=Bulkhead("core-api", limit=4),
        breaker=CircuitBreaker(
            "core-api",
            window=1,
            failure_threshold=0.5,
            open_for_s=15.0,
            clock=clock,
            is_failure=lambda exc: isinstance(exc, Unavailable),
        ),
        retrier=Retrier(
            max_attempts=2,
            attempt_cap_s=0.04,
            sleep=clock.sleep,
            uniform=lambda low, _high: low,
            budget=RetryBudget(initial_retries=3),
        ),
    )
    attempts = 0

    async def call() -> str:
        nonlocal attempts
        attempts += 1
        if attempts == 1:
            clock.advance(0.48)  # leaves 0.12 s: the retry's limit will be the budget's 0.02 s
            raise Unavailable
        await asyncio.sleep(3600)
        return "never"

    with pytest.raises(Unavailable):
        await guarded.execute(call, classify=transient, deadline=Deadline.after(0.6, clock=clock))

    assert guarded.breaker.state is BreakerState.OPEN  # it was a real failure of the dependency
