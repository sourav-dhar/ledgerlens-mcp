"""A circuit breaker per downstream dependency (resilience LLD §4, ADR 0006)."""

import logging
import time
from collections import deque
from collections.abc import Awaitable, Callable
from enum import StrEnum

from kosha_resilience.errors import CircuitOpen, DeadlineExceeded

logger = logging.getLogger(__name__)


class BreakerState(StrEnum):
    CLOSED = "closed"
    HALF_OPEN = "half_open"
    OPEN = "open"
    FORCED_OPEN = "forced_open"

    @property
    def gauge(self) -> int:
        """The ``breaker_state`` gauge value: 0 closed, 1 half-open, 2 open, 3 forced open."""
        return _GAUGE[self]


# The edges of the state diagram in resilience LLD §4; a test holds the two together.
ALLOWED_TRANSITIONS: frozenset[tuple[BreakerState, BreakerState]] = frozenset(
    {
        (BreakerState.CLOSED, BreakerState.OPEN),
        (BreakerState.OPEN, BreakerState.HALF_OPEN),
        (BreakerState.HALF_OPEN, BreakerState.CLOSED),
        (BreakerState.HALF_OPEN, BreakerState.OPEN),
        (BreakerState.CLOSED, BreakerState.FORCED_OPEN),
        (BreakerState.OPEN, BreakerState.FORCED_OPEN),
        (BreakerState.HALF_OPEN, BreakerState.FORCED_OPEN),
        (BreakerState.FORCED_OPEN, BreakerState.CLOSED),
    }
)

_GAUGE = {
    BreakerState.CLOSED: 0,
    BreakerState.HALF_OPEN: 1,
    BreakerState.OPEN: 2,
    BreakerState.FORCED_OPEN: 3,
}


class CircuitBreaker:
    def __init__(
        self,
        name: str,
        *,
        window: int,
        failure_threshold: float,
        open_for_s: float,
        probes: int = 3,
        clock: Callable[[], float] = time.time,
        is_failure: Callable[[Exception], bool] = lambda _: True,
        override: Callable[[], Awaitable[bool]] | None = None,
        override_ttl_s: float = 5.0,
        on_change: Callable[[BreakerState, BreakerState], None] | None = None,
    ) -> None:
        self.name = name
        self._window = window
        self._failure_threshold = failure_threshold
        self._open_for_s = open_for_s
        self._probes = probes
        self._probe_successes = 0
        self._probes_admitted = 0
        self._clock = clock
        self._is_failure = is_failure
        self._override = override
        self._override_ttl_s = override_ttl_s
        self._override_checked_at: float | None = None
        self._on_change = on_change
        self._state = BreakerState.CLOSED
        self._epoch = 0  # advances on every state change; an outcome from an earlier one is stale
        self._outcomes: deque[bool] = deque(maxlen=window)  # True is a failure
        self._opened_at = 0.0

    @property
    def state(self) -> BreakerState:
        self._settle()
        return self._state

    def reopens_in_s(self) -> float:
        """How long until this breaker may let a call through, for a caller to tell its own.

        An open breaker admits probes once ``open_for_s`` has passed since it opened; a forced
        one is read again after the override cache interval, so that is when lifting the
        flag shows. A closed or half-open breaker has nothing to wait for.
        """
        match self.state:
            case BreakerState.OPEN:
                return max(0.0, self._opened_at + self._open_for_s - self._clock())
            case BreakerState.FORCED_OPEN:
                return self._override_ttl_s
            case _:
                return 0.0

    def _settle(self) -> None:
        """Apply the one transition that happens by itself, with time: open to half-open."""
        if self._state is BreakerState.OPEN and self._clock() - self._opened_at >= self._open_for_s:
            self._enter(BreakerState.HALF_OPEN)

    async def refresh(self) -> None:
        """Re-read the operator override, at most once per ``override_ttl_s``.

        An unreadable override is ignored, not obeyed: the breaker keeps the state it has
        (resilience LLD §8, "DynamoDB down: breaker overrides ignored").
        """
        if self._override is None:
            return
        now = self._clock()
        checked_at = self._override_checked_at
        if checked_at is not None and now - checked_at < self._override_ttl_s:
            return
        self._override_checked_at = now
        try:
            forced = await self._override()
        except Exception:
            logger.warning(
                "the breaker override for %s could not be read", self.name, exc_info=True
            )
            return
        if forced and self._state is not BreakerState.FORCED_OPEN:
            self._enter(BreakerState.FORCED_OPEN)
        elif not forced and self._state is BreakerState.FORCED_OPEN:
            self._enter(BreakerState.CLOSED)
            self._outcomes.clear()

    async def call[T](self, call: Callable[[], Awaitable[T]]) -> T:
        await self.refresh()
        state = self.state
        if state is BreakerState.FORCED_OPEN:
            msg = f"the circuit for {self.name} was forced open"
            raise CircuitOpen(msg, forced=True)
        if state is BreakerState.OPEN or (
            state is BreakerState.HALF_OPEN and self._probes_admitted >= self._probes
        ):
            msg = f"the circuit for {self.name} is open"
            raise CircuitOpen(msg)
        probing = state is BreakerState.HALF_OPEN
        if probing:
            self._probes_admitted += 1
        epoch = self._epoch
        try:
            result = await call()
        except DeadlineExceeded:
            # Too little budget was left to ask the dependency anything: it says nothing about
            # the dependency, so it is neither a success nor a failure (see `_release`).
            self._release(probing=probing, epoch=epoch)
            raise
        except Exception as exc:
            self._record(failed=self._is_failure(exc), epoch=epoch)
            raise
        except BaseException:
            # Cancelled (a caller's timeout, a shutdown): no outcome either. Without this a
            # probe cancelled in half-open would keep its slot for ever and the breaker would
            # refuse every call on this instance until it was recycled.
            self._release(probing=probing, epoch=epoch)
            raise
        self._record(failed=False, epoch=epoch)
        return result

    def _release(self, *, probing: bool, epoch: int) -> None:
        """Give back the probe slot a call took that ended with no outcome.

        Only while the breaker is still in the half-open episode that admitted the call: a
        later episode has counted its own probes and this one is not among them.
        """
        if probing and epoch == self._epoch:
            self._probes_admitted -= 1

    def _record(self, *, failed: bool, epoch: int) -> None:
        if epoch != self._epoch:
            return  # admitted before the breaker last changed state: it says nothing about now
        if self._state is BreakerState.HALF_OPEN:
            self._record_probe(failed=failed)
            return
        self._outcomes.append(failed)
        if len(self._outcomes) == self._window and (
            sum(self._outcomes) / self._window >= self._failure_threshold
        ):
            self._open()

    def _record_probe(self, *, failed: bool) -> None:
        if failed:
            self._open()
            return
        self._probe_successes += 1
        if self._probe_successes >= self._probes:
            self._enter(BreakerState.CLOSED)
            self._outcomes.clear()

    def _enter(self, state: BreakerState) -> None:
        before, self._state = self._state, state
        self._epoch += 1
        logger.warning("breaker %s: %s -> %s", self.name, before, state)
        if self._on_change is not None:
            self._on_change(before, state)

    def _open(self) -> None:
        self._enter(BreakerState.OPEN)
        self._opened_at = self._clock()
        self._probe_successes = 0
        self._probes_admitted = 0
