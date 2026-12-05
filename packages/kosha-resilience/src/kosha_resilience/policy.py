"""The layers composed, outer to inner (resilience LLD §1).

deadline -> bulkhead -> circuit breaker -> retry (with budget) -> timeout -> call
"""

from collections.abc import Awaitable, Callable

from kosha_resilience.breaker import CircuitBreaker
from kosha_resilience.bulkhead import Bulkhead
from kosha_resilience.deadline import Deadline
from kosha_resilience.errors import DeadlineExceeded
from kosha_resilience.retry import Retrier, Retry


class Policy:
    """Everything between a caller and one downstream dependency."""

    def __init__(self, *, bulkhead: Bulkhead, breaker: CircuitBreaker, retrier: Retrier) -> None:
        self._bulkhead = bulkhead
        self._breaker = breaker
        self._retrier = retrier

    @property
    def breaker(self) -> CircuitBreaker:
        return self._breaker

    @property
    def bulkhead(self) -> Bulkhead:
        return self._bulkhead

    @property
    def attempt_cap_s(self) -> float:
        """The most one attempt may take when the budget does not shorten it."""
        return self._retrier.attempt_cap_s

    async def execute[T](
        self,
        call: Callable[[], Awaitable[T]],
        *,
        classify: Callable[[Exception], Retry | None],
        deadline: Deadline | None = None,
    ) -> T:
        if deadline is not None and deadline.remaining() <= 0:
            msg = "the request budget is spent"
            raise DeadlineExceeded(msg)
        return await self._bulkhead.run(
            lambda: self._breaker.call(
                lambda: self._retrier.run(call, classify=classify, deadline=deadline)
            )
        )
