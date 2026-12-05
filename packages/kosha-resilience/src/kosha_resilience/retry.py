"""Retry with full jitter and a budget (resilience LLD §3)."""

import asyncio
import random
from collections.abc import Awaitable, Callable
from dataclasses import dataclass

from kosha_resilience.deadline import Deadline
from kosha_resilience.errors import AttemptTimeout, DeadlineExceeded


@dataclass(frozen=True, slots=True)
class Retry:
    """A failure worth another attempt; ``after_s`` is the downstream's own ``Retry-After``."""

    after_s: float | None = None


class RetryBudget:
    """Caps the extra load retries add: a success earns a tenth of a retry, a retry spends one.

    Counted in whole units (one success is one unit, a retry costs ``successes_per_retry``)
    so the ratio is exact; the LLD's "0.1 token per success" is ``successes_per_retry=10``.
    A fresh instance starts with ``initial_retries`` so it can retry before it has history, and
    never banks more than ``max_retries``.
    """

    def __init__(
        self, *, successes_per_retry: int = 10, initial_retries: int = 3, max_retries: int = 10
    ) -> None:
        self._cost = successes_per_retry
        self._ceiling = max_retries * successes_per_retry
        self._units = min(initial_retries, max_retries) * successes_per_retry

    def deposit(self) -> None:
        self._units = min(self._ceiling, self._units + 1)

    def withdraw(self) -> bool:
        """Spend one retry; ``False`` (and nothing spent) when the budget cannot afford it."""
        if self._units < self._cost:
            return False
        self._units -= self._cost
        return True


class Retrier:
    """Runs a call, repeating it while a failure is classified as retryable."""

    def __init__(
        self,
        *,
        max_attempts: int,
        attempt_cap_s: float,
        budget: RetryBudget | None = None,
        margin_s: float = 0.1,
        base_s: float = 0.1,
        cap_s: float = 2.0,
        sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
        uniform: Callable[[float, float], float] = random.uniform,
    ) -> None:
        self._max_attempts = max_attempts
        self._attempt_cap_s = attempt_cap_s
        self._budget = budget or RetryBudget()
        self._margin_s = margin_s
        self._base_s = base_s
        self._cap_s = cap_s
        self._sleep = sleep
        self._uniform = uniform

    @property
    def attempt_cap_s(self) -> float:
        """The most one attempt may take when the budget does not shorten it."""
        return self._attempt_cap_s

    async def run[T](
        self,
        call: Callable[[], Awaitable[T]],
        *,
        classify: Callable[[Exception], Retry | None],
        deadline: Deadline | None = None,
    ) -> T:
        attempt = 1
        earlier: Exception | None = None  # the failure the last retry followed
        while True:
            try:
                timeout_s = self._attempt_cap_s
                if deadline is not None:
                    timeout_s = deadline.attempt_timeout(
                        cap_s=self._attempt_cap_s, margin_s=self._margin_s
                    )
                result = await self._attempt(
                    call, timeout_s, budget_limited=timeout_s < self._attempt_cap_s
                )
            except DeadlineExceeded:
                # The budget ran out before this attempt could tell us anything. If an earlier
                # attempt did fail, that failure is what the dependency did, and it must not be
                # thrown away: a retry that does not fit leaves the original failure (§3).
                if earlier is not None:
                    # Not `from`: it keeps the failure's own cause, which is what we are showing.
                    raise earlier  # noqa: B904
                raise
            except Exception as exc:
                decision = classify(exc)
                if decision is None or attempt >= self._max_attempts:
                    raise
                pause_s = self._pause(retry=attempt, asked_s=decision.after_s)
                if deadline is not None and pause_s + self._attempt_cap_s > deadline.remaining():
                    raise
                if not self._budget.withdraw():
                    raise
                earlier = exc
            else:
                self._budget.deposit()
                return result
            await self._sleep(pause_s)
            attempt += 1

    def _pause(self, *, retry: int, asked_s: float | None) -> float:
        """Full jitter, uniform between zero and ``min(cap, base * 2^retry)``, or the longer
        pause the downstream asked for with ``Retry-After``."""
        jittered_s = self._uniform(0.0, min(self._cap_s, self._base_s * 2**retry))
        return jittered_s if asked_s is None else max(jittered_s, asked_s)

    @staticmethod
    async def _attempt[T](
        call: Callable[[], Awaitable[T]], timeout_s: float, *, budget_limited: bool
    ) -> T:
        """One attempt, ended at ``timeout_s``.

        If the cap set that limit, the dependency was given all the time it is meant to need and
        did not answer: an ``AttemptTimeout``, evidence about the dependency. If the caller's
        budget set it (less than the cap), not answering in that time says nothing about the
        dependency, and is ``DeadlineExceeded`` like any other spent budget: no outcome for the
        breaker, which a caller with a short budget could otherwise use to open it for everyone.
        """
        scope = asyncio.timeout(timeout_s)
        try:
            async with scope:
                return await call()
        except TimeoutError as exc:
            if not scope.expired():
                raise  # the call's own timeout, not ours: the caller classifies it as it is
            msg = f"no answer within {timeout_s:.3f} s"
            if budget_limited:
                raise DeadlineExceeded(msg) from exc
            raise AttemptTimeout(msg) from exc
