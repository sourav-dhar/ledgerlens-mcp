"""The breaker against random histories: whatever happens, it obeys its diagram and heals."""

import asyncio
import contextlib

from fake_time import FakeClock
from hypothesis import settings
from hypothesis import strategies as st
from hypothesis.stateful import RuleBasedStateMachine, precondition, rule

from kosha_resilience.breaker import ALLOWED_TRANSITIONS, BreakerState, CircuitBreaker
from kosha_resilience.errors import CircuitOpen, DeadlineExceeded

OPEN_FOR_S = 15.0
OVERRIDE_TTL_S = 5.0


class Boom(Exception):  # noqa: N818 (a stand-in for a downstream failure)
    pass


class Healthy4xx(Exception):  # noqa: N818 (an error that says the downstream is fine)
    pass


class BreakerMachine(RuleBasedStateMachine):
    def __init__(self) -> None:
        super().__init__()
        self.clock = FakeClock()
        self.forced = False
        self.reached_downstream = 0
        self.transitions: list[tuple[BreakerState, BreakerState]] = []
        self.circuit = CircuitBreaker(
            "core-api",
            window=6,
            failure_threshold=0.5,
            open_for_s=OPEN_FOR_S,
            clock=self.clock,
            is_failure=lambda exc: isinstance(exc, Boom),
            override=self._override,
            override_ttl_s=OVERRIDE_TTL_S,
            on_change=lambda before, after: self.transitions.append((before, after)),
        )

    async def _override(self) -> bool:
        return self.forced

    def _call(self, outcome: type[Exception] | None) -> None:
        async def downstream() -> str:
            self.reached_downstream += 1
            if outcome is not None:
                raise outcome
            return "ok"

        with contextlib.suppress(CircuitOpen, Boom, Healthy4xx, DeadlineExceeded):
            asyncio.run(self.circuit.call(downstream))

    @rule()
    def a_call_succeeds(self) -> None:
        self._call(None)

    @rule()
    def a_call_fails(self) -> None:
        self._call(Boom)

    @rule()
    def the_window_fails(self) -> None:
        for _ in range(6):  # a whole window, so that the breaker is often open or half-open
            self._call(Boom)

    @precondition(
        lambda self: (
            self.circuit.state in (BreakerState.CLOSED, BreakerState.HALF_OPEN) and not self.forced
        )
    )
    @rule()
    def a_call_runs_out_of_budget(self) -> None:
        state = self.circuit.state  # read first: it may settle open -> half-open by itself
        transitions = len(self.transitions)
        self._call(DeadlineExceeded)
        assert self.circuit.state is state  # it says nothing about the dependency
        assert len(self.transitions) == transitions

    @rule()
    def the_cool_down_passes(self) -> None:
        self.clock.advance(OPEN_FOR_S)

    @precondition(lambda self: self.circuit.state is BreakerState.HALF_OPEN and not self.forced)
    @rule()
    def probes_that_run_out_of_budget_leave_the_slots_free(self) -> None:
        for _ in range(3):  # as many as there are probe slots: a leak per call would wedge it
            self._call(DeadlineExceeded)
        before = self.reached_downstream
        self._call(None)
        assert self.reached_downstream == before + 1  # a probe is still admitted

    @rule()
    def a_call_gets_a_client_error(self) -> None:
        self._call(Healthy4xx)

    @rule(seconds=st.floats(min_value=0.0, max_value=40.0))
    def time_passes(self, seconds: float) -> None:
        self.clock.advance(seconds)

    @rule()
    def the_operator_forces_it_open(self) -> None:
        self.forced = True
        self.clock.advance(OVERRIDE_TTL_S)
        asyncio.run(self.circuit.refresh())
        assert self.circuit.state is BreakerState.FORCED_OPEN

    @rule()
    def the_operator_clears_it(self) -> None:
        self.forced = False
        self.clock.advance(OVERRIDE_TTL_S)
        asyncio.run(self.circuit.refresh())
        assert self.circuit.state is not BreakerState.FORCED_OPEN

    @precondition(lambda self: self.circuit.state is BreakerState.OPEN and not self.forced)
    @rule()
    def an_open_breaker_never_reaches_the_downstream(self) -> None:
        before = self.reached_downstream
        self._call(None)
        assert self.reached_downstream == before

    @rule()
    def it_always_heals_once_the_dependency_does(self) -> None:
        # Failures linger in a count-based window, so a few good calls can still trip it (3 bad
        # and 3 good of 6 is half). Sustained health must still end closed: each round lets the
        # cool-down pass and makes one good call, and a window of six needs at most a dozen.
        self.forced = False
        self.clock.advance(OVERRIDE_TTL_S)
        asyncio.run(self.circuit.refresh())
        for _ in range(12):
            self.clock.advance(OPEN_FOR_S)
            self._call(None)
        assert self.circuit.state is BreakerState.CLOSED

    @rule()
    def the_gauge_matches_the_state(self) -> None:
        expected = {"closed": 0, "half_open": 1, "open": 2, "forced_open": 3}
        assert self.circuit.state.gauge == expected[self.circuit.state.value]

    def teardown(self) -> None:
        assert set(self.transitions) <= ALLOWED_TRANSITIONS


TestBreakerMachine = BreakerMachine.TestCase
TestBreakerMachine.settings = settings(max_examples=75, stateful_step_count=40, deadline=None)
