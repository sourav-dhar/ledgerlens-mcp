import asyncio
import re
from pathlib import Path

import pytest
from fake_time import FakeClock

from kosha_resilience.breaker import ALLOWED_TRANSITIONS, BreakerState, CircuitBreaker
from kosha_resilience.errors import CircuitOpen, DeadlineExceeded

pytestmark = pytest.mark.anyio

LLD = Path(__file__).parents[3] / "docs" / "architecture" / "lld" / "resilience.md"


class Boom(Exception):  # noqa: N818 (a stand-in for a downstream failure)
    pass


class NotFound(Exception):  # noqa: N818 (a stand-in for a 4xx: the downstream is healthy)
    pass


async def succeed() -> str:
    return "ok"


async def fail() -> str:
    raise Boom


def only_boom_is_a_failure(exc: Exception) -> bool:
    return isinstance(exc, Boom)


class FakeOverride:
    """The fleet-wide force-open flag an operator sets; counts how often it is read."""

    def __init__(self) -> None:
        self.forced = False
        self.reads = 0
        self.broken = False

    async def __call__(self) -> bool:
        self.reads += 1
        if self.broken:
            msg = "the override store is down"
            raise ConnectionError(msg)
        return self.forced


transitions: list[tuple[BreakerState, BreakerState]] = []


@pytest.fixture(autouse=True)
def _forget_transitions() -> None:
    transitions.clear()


def breaker(
    clock: FakeClock | None = None, override: FakeOverride | None = None, **overrides: float
) -> CircuitBreaker:
    """A small breaker: it judges the last 4 calls, and trips at half of them failing."""
    settings: dict[str, float] = {"window": 4, "failure_threshold": 0.5, "open_for_s": 15.0}
    settings.update(overrides)
    return CircuitBreaker(
        "core-api",
        window=int(settings["window"]),
        failure_threshold=settings["failure_threshold"],
        open_for_s=settings["open_for_s"],
        clock=clock or FakeClock(),
        is_failure=only_boom_is_a_failure,
        override=override,
        on_change=lambda before, after: transitions.append((before, after)),
    )


async def test_a_closed_breaker_passes_calls_through() -> None:
    circuit = breaker()

    assert await circuit.call(succeed) == "ok"
    assert circuit.state is BreakerState.CLOSED
    assert circuit.state.gauge == 0


async def _run(circuit: CircuitBreaker, outcomes: str) -> None:
    """Make one call per letter: ``s`` succeeds, ``f`` fails (the failure reaches the caller)."""
    for outcome in outcomes:
        if outcome == "s":
            await circuit.call(succeed)
        else:
            with pytest.raises(Boom):
                await circuit.call(fail)


async def test_it_opens_when_half_of_a_full_window_failed_and_then_fails_fast() -> None:
    circuit = breaker()
    await _run(circuit, "sfsf")

    assert circuit.state is BreakerState.OPEN
    assert circuit.state.gauge == 2

    reached_downstream = False

    async def downstream() -> str:
        nonlocal reached_downstream
        reached_downstream = True
        return "ok"

    with pytest.raises(CircuitOpen):
        await circuit.call(downstream)
    assert not reached_downstream


async def test_it_does_not_judge_a_window_that_is_not_yet_full() -> None:
    circuit = breaker()

    await _run(circuit, "fff")  # every call so far failed, but only three of four are known

    assert circuit.state is BreakerState.CLOSED


async def test_an_error_the_classifier_does_not_call_a_failure_counts_as_a_healthy_answer() -> None:
    circuit = breaker()

    async def missing() -> str:
        raise NotFound

    for _ in range(8):  # more than a window of them
        with pytest.raises(NotFound):
            await circuit.call(missing)

    assert circuit.state is BreakerState.CLOSED


async def test_only_the_last_window_of_calls_counts() -> None:
    circuit = breaker()
    await _run(circuit, "sssf")  # 1 failure in 4

    assert circuit.state is BreakerState.CLOSED

    await _run(circuit, "f")  # the window is now s, s, f, f: half; a running total would say 2/5

    assert circuit.state is BreakerState.OPEN


async def test_after_the_open_duration_it_lets_probes_through_but_not_before() -> None:
    clock = FakeClock()
    circuit = breaker(clock)
    await _run(circuit, "sfsf")

    clock.advance(14.0)
    assert circuit.state is BreakerState.OPEN

    clock.advance(1.0)  # 15 s in all
    assert circuit.state is BreakerState.HALF_OPEN
    assert circuit.state.gauge == 1


async def _half_open(clock: FakeClock) -> CircuitBreaker:
    circuit = breaker(clock)
    await _run(circuit, "sfsf")
    clock.advance(15.0)
    assert circuit.state is BreakerState.HALF_OPEN
    return circuit


async def test_three_successful_probes_close_it_with_a_fresh_window() -> None:
    circuit = await _half_open(FakeClock())

    await _run(circuit, "ss")
    assert circuit.state is BreakerState.HALF_OPEN  # two of three is not enough

    await _run(circuit, "s")
    assert circuit.state is BreakerState.CLOSED

    await _run(circuit, "fff")  # the old window is forgotten: three failures do not fill it
    assert circuit.state is BreakerState.CLOSED


async def test_one_failed_probe_reopens_it_for_a_full_open_duration() -> None:
    clock = FakeClock()
    circuit = await _half_open(clock)

    await _run(circuit, "sf")
    assert circuit.state is BreakerState.OPEN

    clock.advance(14.0)  # 14 s after the failed probe, though 29 s after the first trip
    assert circuit.state is BreakerState.OPEN

    clock.advance(1.0)
    assert circuit.state is BreakerState.HALF_OPEN


async def test_while_three_probes_are_in_flight_a_fourth_call_fails_fast() -> None:
    circuit = await _half_open(FakeClock())
    gate = asyncio.Event()

    async def slow_but_healthy() -> str:
        await gate.wait()
        return "ok"

    probes = [asyncio.create_task(circuit.call(slow_but_healthy)) for _ in range(3)]
    await asyncio.sleep(0)  # let all three start

    with pytest.raises(CircuitOpen):
        await circuit.call(succeed)

    gate.set()
    assert await asyncio.gather(*probes) == ["ok", "ok", "ok"]
    assert circuit.state is BreakerState.CLOSED


async def test_a_slow_probe_from_an_earlier_episode_does_not_count_toward_closing_a_later_one() -> (
    None
):
    clock = FakeClock()
    circuit = await _half_open(clock)
    gate = asyncio.Event()

    async def slow_but_healthy() -> str:
        await gate.wait()
        return "ok"

    stale = [asyncio.create_task(circuit.call(slow_but_healthy)) for _ in range(2)]
    await asyncio.sleep(0)
    await _run(circuit, "f")  # the third probe fails: open again, with two probes still out

    clock.advance(15.0)
    assert circuit.state is BreakerState.HALF_OPEN  # a new episode begins

    gate.set()
    await asyncio.gather(*stale)  # the old probes finally answer, successfully
    assert circuit.state is BreakerState.HALF_OPEN  # they say nothing about this episode

    await _run(circuit, "ss")
    assert circuit.state is BreakerState.HALF_OPEN

    await _run(circuit, "s")
    assert circuit.state is BreakerState.CLOSED


async def test_an_operator_override_forces_it_open_until_the_override_is_cleared() -> None:
    clock = FakeClock()
    override = FakeOverride()
    circuit = breaker(clock, override)
    await _run(circuit, "s")

    override.forced = True
    clock.advance(5.0)
    with pytest.raises(CircuitOpen) as refused:
        await circuit.call(succeed)
    assert refused.value.forced
    assert circuit.state is BreakerState.FORCED_OPEN
    assert circuit.state.gauge == 3

    override.forced = False
    clock.advance(5.0)
    assert await circuit.call(succeed) == "ok"
    assert circuit.state is BreakerState.CLOSED


async def test_the_override_is_read_at_most_once_every_five_seconds() -> None:
    clock = FakeClock()
    override = FakeOverride()
    circuit = breaker(clock, override)

    for _ in range(10):
        await circuit.call(succeed)
        clock.advance(0.4)  # ten calls over 4 s
    assert override.reads == 1

    clock.advance(1.0)  # 5 s since the read
    await circuit.call(succeed)
    assert override.reads == 2


async def test_an_override_that_cannot_be_read_is_ignored_in_both_directions() -> None:
    clock = FakeClock()
    override = FakeOverride()
    circuit = breaker(clock, override)

    override.broken = True
    assert await circuit.call(succeed) == "ok"  # unreadable is not "forced"

    override.broken = False
    override.forced = True
    clock.advance(5.0)
    await circuit.refresh()
    assert circuit.state is BreakerState.FORCED_OPEN

    override.broken = True
    clock.advance(5.0)
    with pytest.raises(CircuitOpen):  # unreadable is not "cleared" either
        await circuit.call(succeed)
    assert circuit.state is BreakerState.FORCED_OPEN


async def test_clearing_the_override_closes_a_breaker_that_was_open_before_it() -> None:
    clock = FakeClock()
    override = FakeOverride()
    circuit = breaker(clock, override)
    await _run(circuit, "sfsf")
    assert circuit.state is BreakerState.OPEN

    override.forced = True
    clock.advance(5.0)
    await circuit.refresh()
    assert circuit.state is BreakerState.FORCED_OPEN

    override.forced = False
    clock.advance(5.0)
    await circuit.refresh()
    assert circuit.state is BreakerState.CLOSED  # LLD §4: forced_open -> closed
    assert await circuit.call(succeed) == "ok"


async def test_every_state_change_is_reported_with_where_it_came_from() -> None:
    clock = FakeClock()
    circuit = await _half_open(clock)
    await _run(circuit, "sss")

    assert transitions == [
        (BreakerState.CLOSED, BreakerState.OPEN),
        (BreakerState.OPEN, BreakerState.HALF_OPEN),
        (BreakerState.HALF_OPEN, BreakerState.CLOSED),
    ]


def test_the_transitions_in_code_are_exactly_the_edges_of_the_lld_diagram() -> None:
    section = re.search(
        r"^## 4\. Circuit breaker\n(.*?)^## 5\.",
        LLD.read_text(encoding="utf-8"),
        re.MULTILINE | re.DOTALL,
    )
    assert section is not None, "the LLD no longer has its §4 breaker section"
    edges = {
        (before, after)
        for before, after in re.findall(
            r"^\s+(\S+) --> (\S+?)(?::.*)?$", section.group(1), flags=re.MULTILINE
        )
        if before != "[*]"
    }

    assert edges, "no edges parsed: the diagram or this pattern changed"
    assert {(before.value, after.value) for before, after in ALLOWED_TRANSITIONS} == edges


async def _out_of_time() -> str:
    msg = "the request budget ran out"
    raise DeadlineExceeded(msg)


async def test_a_spent_budget_inside_a_probe_says_nothing_about_the_dependency() -> None:
    circuit = await _half_open(FakeClock())

    for _ in range(3):  # three "probes" that never reached the dependency
        with pytest.raises(DeadlineExceeded):
            await circuit.call(_out_of_time)

    assert circuit.state is BreakerState.HALF_OPEN  # it used to close with no real probe
    await _run(circuit, "sss")  # the probe slots were given back, so real probes still count
    assert circuit.state is BreakerState.CLOSED


async def test_a_spent_budget_does_not_count_toward_the_window_of_a_closed_breaker() -> None:
    circuit = breaker(failure_threshold=0.75)
    await _run(circuit, "ff")

    for _ in range(2):  # counted as healthy answers, the window would become f, f, s, s
        with pytest.raises(DeadlineExceeded):
            await circuit.call(_out_of_time)
    assert circuit.state is BreakerState.CLOSED

    await _run(circuit, "ff")  # the window is f, f, f, f: three quarters failed
    assert circuit.state is BreakerState.OPEN


async def test_a_spent_budget_from_an_earlier_episode_does_not_free_a_slot_in_a_later_one() -> None:
    clock = FakeClock()
    circuit = await _half_open(clock)
    gate, hold = asyncio.Event(), asyncio.Event()

    async def slow_then_out_of_time() -> str:
        await gate.wait()
        raise DeadlineExceeded("the request budget ran out")

    async def held() -> str:
        await hold.wait()
        return "ok"

    stale = asyncio.create_task(circuit.call(slow_then_out_of_time))
    await asyncio.sleep(0)
    await _run(circuit, "f")  # a second probe fails: open again, the first still out
    clock.advance(15.0)
    assert circuit.state is BreakerState.HALF_OPEN  # a new episode

    probes = [asyncio.create_task(circuit.call(held)) for _ in range(3)]
    await asyncio.sleep(0)
    gate.set()
    with pytest.raises(DeadlineExceeded):
        await stale  # the old probe's budget runs out in the middle of the new episode

    with pytest.raises(CircuitOpen):  # still three in flight: its release must not free a slot
        await circuit.call(succeed)
    hold.set()
    await asyncio.gather(*probes)
    assert circuit.state is BreakerState.CLOSED


async def test_a_cancelled_probe_gives_its_slot_back() -> None:
    circuit = await _half_open(FakeClock())

    async def hangs() -> str:
        await asyncio.Event().wait()
        return "never"

    # The audit write is bounded by an asyncio.timeout around the policy: it cancels the probe.
    with pytest.raises(TimeoutError):
        async with asyncio.timeout(0.01):
            await circuit.call(hangs)

    assert circuit.state is BreakerState.HALF_OPEN
    await _run(circuit, "sss")  # a leaked slot would refuse the third probe and wedge it
    assert circuit.state is BreakerState.CLOSED


async def test_a_closed_breaker_has_nothing_to_wait_for() -> None:
    assert breaker().reopens_in_s() == 0.0


async def test_an_open_breaker_says_how_long_until_it_lets_a_probe_through() -> None:
    clock = FakeClock()
    circuit = breaker(clock)
    await _run(circuit, "sfsf")
    assert circuit.reopens_in_s() == 15.0

    clock.advance(4.0)

    assert circuit.reopens_in_s() == 11.0


async def test_a_breaker_that_may_probe_again_has_nothing_to_wait_for() -> None:
    clock = FakeClock()
    circuit = breaker(clock)
    await _run(circuit, "sfsf")

    clock.advance(15.0)

    assert circuit.state is BreakerState.HALF_OPEN
    assert circuit.reopens_in_s() == 0.0


async def test_a_forced_open_breaker_says_to_ask_again_after_the_override_cache_interval() -> None:
    clock = FakeClock()
    override = FakeOverride()
    circuit = breaker(clock, override)
    override.forced = True
    with pytest.raises(CircuitOpen):
        await circuit.call(succeed)
    assert circuit.state is BreakerState.FORCED_OPEN

    clock.advance(2.0)

    assert circuit.reopens_in_s() == 5.0  # the flag is cached 5 s, so lifting it shows by then
