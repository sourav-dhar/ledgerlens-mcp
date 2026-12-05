import asyncio
import random
from collections.abc import Callable

import pytest
from fake_time import FakeClock
from hypothesis import given
from hypothesis import strategies as st

from kosha_resilience.deadline import Deadline
from kosha_resilience.errors import AttemptTimeout, DeadlineExceeded
from kosha_resilience.retry import Retrier, Retry, RetryBudget

pytestmark = pytest.mark.anyio


class Unavailable(Exception):  # noqa: N818 (a stand-in for a downstream's 503)
    pass


def transient(exc: Exception) -> Retry | None:
    return Retry() if isinstance(exc, Unavailable) else None


HANG = object()  # an outcome that never answers


class Scripted:
    """A downstream that answers with each outcome in turn; an exception is raised, not returned."""

    def __init__(self, *outcomes: str | Exception | object) -> None:
        self._outcomes = list(outcomes)
        self.calls = 0

    async def __call__(self) -> str:
        outcome = self._outcomes[self.calls]
        self.calls += 1
        if outcome is HANG:
            await asyncio.sleep(3600)
        if isinstance(outcome, Exception):
            raise outcome
        return str(outcome)


async def test_a_call_that_succeeds_is_made_once() -> None:
    downstream = Scripted("ok")
    retrier = Retrier(max_attempts=3, attempt_cap_s=2.0)

    result = await retrier.run(downstream, classify=lambda _: None)

    assert result == "ok"
    assert downstream.calls == 1


async def test_a_retryable_failure_is_retried_after_a_pause() -> None:
    clock = FakeClock()
    downstream = Scripted(Unavailable(), "ok")
    retrier = Retrier(max_attempts=3, attempt_cap_s=2.0, sleep=clock.sleep)

    result = await retrier.run(downstream, classify=transient)

    assert result == "ok"
    assert downstream.calls == 2
    assert len(clock.sleeps) == 1


async def test_an_error_that_is_not_retryable_surfaces_at_once() -> None:
    clock = FakeClock()
    downstream = Scripted(ValueError("bad request"), "ok")
    retrier = Retrier(max_attempts=3, attempt_cap_s=2.0, sleep=clock.sleep)

    with pytest.raises(ValueError, match="bad request"):
        await retrier.run(downstream, classify=transient)

    assert downstream.calls == 1
    assert clock.sleeps == []


async def test_it_gives_up_after_the_last_attempt_with_the_last_error() -> None:
    clock = FakeClock()
    downstream = Scripted(Unavailable("first"), Unavailable("second"), Unavailable("third"))
    retrier = Retrier(max_attempts=3, attempt_cap_s=2.0, sleep=clock.sleep)

    with pytest.raises(Unavailable, match="third"):
        await retrier.run(downstream, classify=transient)

    assert downstream.calls == 3
    assert len(clock.sleeps) == 2  # a pause between attempts, none after the last


# LLD §3 with base 100 ms and cap 2 s: before retry n the pause is at most min(2, 0.1 * 2^n).
WORKED_CEILINGS = [0.2, 0.4, 0.8, 1.6, 2.0, 2.0]


async def _pauses(uniform: Callable[[float, float], float]) -> list[float]:
    clock = FakeClock()
    downstream = Scripted(*[Unavailable()] * len(WORKED_CEILINGS), "ok")
    retrier = Retrier(
        max_attempts=len(WORKED_CEILINGS) + 1,
        attempt_cap_s=2.0,
        budget=RetryBudget(initial_retries=10),  # these tests are not about the budget
        sleep=clock.sleep,
        uniform=uniform,
    )
    await retrier.run(downstream, classify=transient)
    return clock.sleeps


async def test_the_pause_before_each_retry_is_drawn_up_to_a_doubling_ceiling_with_a_cap() -> None:
    assert await _pauses(lambda _low, high: high) == WORKED_CEILINGS


async def test_the_pause_is_drawn_from_zero_so_retries_do_not_synchronise() -> None:
    assert await _pauses(lambda low, _high: low) == [0.0] * len(WORKED_CEILINGS)


@given(seed=st.integers())
async def test_whatever_is_drawn_no_pause_exceeds_its_ceiling(seed: int) -> None:
    pauses = await _pauses(random.Random(seed).uniform)

    assert all(
        0.0 <= pause <= ceiling for pause, ceiling in zip(pauses, WORKED_CEILINGS, strict=True)
    )


@pytest.mark.parametrize(
    ("after_s", "drawn", "expected_pause_s"),
    [
        (1.5, "low", 1.5),  # the downstream asks for more than the jitter drew: wait for it
        (0.05, "high", 0.2),  # it asks for less than the jitter drew: the jitter stands
    ],
)
async def test_a_retry_after_is_a_floor_under_the_jittered_pause(
    after_s: float, drawn: str, expected_pause_s: float
) -> None:
    clock = FakeClock()
    retrier = Retrier(
        max_attempts=2,
        attempt_cap_s=2.0,
        sleep=clock.sleep,
        uniform=(lambda low, _high: low) if drawn == "low" else (lambda _low, high: high),
    )

    await retrier.run(Scripted(Unavailable(), "ok"), classify=lambda _: Retry(after_s=after_s))

    assert clock.sleeps == [expected_pause_s]


async def test_an_empty_budget_means_no_retry() -> None:
    clock = FakeClock()
    downstream = Scripted(Unavailable("down"), "ok")
    retrier = Retrier(
        max_attempts=3,
        attempt_cap_s=2.0,
        budget=RetryBudget(initial_retries=0),
        sleep=clock.sleep,
    )

    with pytest.raises(Unavailable, match="down"):
        await retrier.run(downstream, classify=transient)

    assert downstream.calls == 1
    assert clock.sleeps == []


@pytest.mark.parametrize(("successes", "retried"), [(9, False), (10, True)])
async def test_ten_successes_earn_one_retry(successes: int, retried: bool) -> None:
    budget = RetryBudget(successes_per_retry=10, initial_retries=0)
    retrier = Retrier(max_attempts=2, attempt_cap_s=2.0, budget=budget, sleep=FakeClock().sleep)
    for _ in range(successes):
        await retrier.run(Scripted("ok"), classify=transient)
    downstream = Scripted(Unavailable(), "ok")

    if retried:
        assert await retrier.run(downstream, classify=transient) == "ok"
        assert downstream.calls == 2
    else:
        with pytest.raises(Unavailable):
            await retrier.run(downstream, classify=transient)
        assert downstream.calls == 1


@given(failures_before_success=st.lists(st.integers(min_value=0, max_value=4), max_size=200))
async def test_retries_never_add_more_than_a_tenth_of_the_load_beyond_the_initial_allowance(
    failures_before_success: list[int],
) -> None:
    initial_retries = 3
    retrier = Retrier(
        max_attempts=5,
        attempt_cap_s=2.0,
        budget=RetryBudget(successes_per_retry=10, initial_retries=initial_retries),
        sleep=FakeClock().sleep,
    )
    attempts = successes = 0
    for failures in failures_before_success:
        downstream = Scripted(*[Unavailable()] * failures, "ok")
        try:
            await retrier.run(downstream, classify=transient)
            successes += 1
        except Unavailable:
            pass
        attempts += downstream.calls

    retries = attempts - len(failures_before_success)
    assert retries * 10 <= initial_retries * 10 + successes


@pytest.mark.parametrize(("remaining_s", "retried"), [(0.6, False), (0.8, True)])
async def test_a_retry_is_skipped_when_its_pause_and_attempt_would_outlast_the_deadline(
    remaining_s: float, retried: bool
) -> None:
    # The first retry pauses 0.2 s (the drawn ceiling) and may then run for 0.5 s: 0.7 s.
    clock = FakeClock()
    retrier = Retrier(
        max_attempts=2,
        attempt_cap_s=0.5,
        sleep=clock.sleep,
        uniform=lambda _low, high: high,
    )
    downstream = Scripted(Unavailable("down"), "ok")

    outcome = retrier.run(
        downstream, classify=transient, deadline=Deadline.after(remaining_s, clock=clock)
    )

    if retried:
        assert await outcome == "ok"
        assert downstream.calls == 2
    else:
        with pytest.raises(Unavailable, match="down"):
            await outcome
        assert downstream.calls == 1
        assert clock.sleeps == []  # it did not wait for a retry it would not make


async def test_nothing_is_called_once_the_deadline_is_spent() -> None:
    clock = FakeClock()
    deadline = Deadline.after(1.0, clock=clock)
    clock.advance(1.0)
    downstream = Scripted("ok")
    retrier = Retrier(max_attempts=3, attempt_cap_s=2.0)

    with pytest.raises(DeadlineExceeded):
        await retrier.run(downstream, classify=transient, deadline=deadline)

    assert downstream.calls == 0


def transient_or_timeout(exc: Exception) -> Retry | None:
    return Retry() if isinstance(exc, Unavailable | AttemptTimeout) else None


async def test_an_attempt_that_hangs_is_cut_off_at_the_attempt_cap_and_can_be_retried() -> None:
    downstream = Scripted(HANG, "ok")
    retrier = Retrier(
        max_attempts=2, attempt_cap_s=0.02, sleep=FakeClock().sleep, uniform=lambda low, _: low
    )

    assert await retrier.run(downstream, classify=transient_or_timeout) == "ok"
    assert downstream.calls == 2


async def test_a_timeout_the_budget_set_is_the_budgets_not_the_dependencys() -> None:
    # 0.12 s remain and the margin is 0.1 s: the attempt may take 20 ms, not the 3600 s cap. That
    # it did not finish in 20 ms says nothing about the dependency: the caller's budget ran out.
    deadline = Deadline.after(0.12, clock=FakeClock())
    retrier = Retrier(max_attempts=1, attempt_cap_s=3600.0, margin_s=0.1)

    with pytest.raises(DeadlineExceeded):
        await retrier.run(Scripted(HANG), classify=transient_or_timeout, deadline=deadline)


async def test_a_timeout_the_attempt_cap_set_is_the_dependencys_even_under_a_deadline() -> None:
    # Plenty of budget (10 s) and a 20 ms cap: the cap ended it, which is the dependency's doing.
    deadline = Deadline.after(10.0, clock=FakeClock())
    retrier = Retrier(max_attempts=1, attempt_cap_s=0.02, margin_s=0.1)

    with pytest.raises(AttemptTimeout):
        await retrier.run(Scripted(HANG), classify=transient_or_timeout, deadline=deadline)


async def test_a_timeout_raised_by_the_call_itself_is_not_mistaken_for_the_attempt_timeout() -> (
    None
):
    retrier = Retrier(max_attempts=2, attempt_cap_s=2.0)

    with pytest.raises(TimeoutError, match="its own") as caught:
        await retrier.run(Scripted(TimeoutError("its own")), classify=lambda _: None)

    assert not isinstance(caught.value, AttemptTimeout)


def _retrier_with_a_small_cap(clock: FakeClock) -> Retrier:
    return Retrier(
        max_attempts=2,
        attempt_cap_s=0.04,
        margin_s=0.1,
        sleep=clock.sleep,
        uniform=lambda low, _high: low,
        budget=RetryBudget(initial_retries=3),
    )


@pytest.mark.parametrize(
    ("spent_by_the_first_attempt_s", "what_the_retry_does"),
    [
        (0.48, "hangs"),  # 0.12 s left: the retry fits its cap, but its limit is 0.02 s
        (0.52, "is_never_started"),  # 0.08 s left: less than the margin, nothing to run in
    ],
)
async def test_a_budget_limited_retry_does_not_discard_the_failure_before_it(
    spent_by_the_first_attempt_s: float, what_the_retry_does: str
) -> None:
    clock = FakeClock()
    attempts = 0

    async def call() -> str:
        nonlocal attempts
        attempts += 1
        if attempts == 1:
            clock.advance(spent_by_the_first_attempt_s)
            raise Unavailable("the dependency failed")
        await asyncio.sleep(3600)
        return "never"

    with pytest.raises(Unavailable, match="the dependency failed"):  # the evidence survives
        await _retrier_with_a_small_cap(clock).run(
            call, classify=transient, deadline=Deadline.after(0.6, clock=clock)
        )

    assert attempts == (2 if what_the_retry_does == "hangs" else 1)


async def test_a_deadline_error_raised_by_a_retry_does_not_discard_the_failure_before_it() -> None:
    downstream = Scripted(Unavailable("first"), DeadlineExceeded("no time left to ask"))
    retrier = Retrier(max_attempts=2, attempt_cap_s=2.0, sleep=FakeClock().sleep)

    with pytest.raises(Unavailable, match="first"):
        await retrier.run(downstream, classify=transient)

    assert downstream.calls == 2
