"""Charge a call's weight to a principal's bucket and its client's, or say how long to wait."""

import asyncio
import logging
from collections.abc import Callable
from dataclasses import dataclass

from mcp_gateway.ratelimit.buckets import (
    BucketState,
    BucketStore,
    InMemoryStore,
    Limit,
    Policy,
    StoreUnavailableError,
)

logger = logging.getLogger(__name__)

MAX_ATTEMPTS = 3
"""Compare-and-set retries before a contended bucket counts as unavailable."""

type Clock = Callable[[], float]
"""Seconds since the epoch. Buckets are shared between instances, so it is wall-clock time."""


@dataclass(frozen=True, slots=True)
class Decision:
    allowed: bool
    retry_after_s: float
    """Seconds until a call of this weight would be allowed; 0 when it is."""
    remaining: float
    """Tokens left in the tighter bucket after this call."""
    bucket: str
    """Which bucket is the tighter one: ``principal`` or ``client``."""
    reset_s: float
    """Seconds until that bucket is full again."""


@dataclass(frozen=True, slots=True)
class _Taken:
    bucket: str
    allowed: bool
    retry_after_s: float
    tokens: float
    reset_s: float


class RateLimiter:
    """Two buckets per call: the principal's fair share, and its client's ceiling.

    A call proceeds only if both have enough tokens. The two are charged in parallel, and a
    bucket that was charged is refunded when the other refuses, so a refused call costs the
    caller nothing.

    When the shared store is down or stays contended, the instance fails soft (ADR 0015): it
    limits with its own in-memory buckets, which have the same parameters, so the worst case
    is the limit times the number of warm instances rather than no limit. The next call that
    reaches the shared store goes back to it.
    """

    def __init__(
        self,
        store: BucketStore,
        policy: Policy,
        *,
        clock: Clock,
        fallback: BucketStore | None = None,
    ) -> None:
        self._store = store
        self._fallback = fallback or InMemoryStore()
        self.policy = policy
        self._clock = clock
        self.degraded = False
        """True while calls are being limited by this instance's own buckets."""

    async def take(self, *, client_id: str, sub: str, weight: int) -> Decision:
        try:
            decision = await self._charge(self._store, client_id, sub, weight)
        except StoreUnavailableError:
            if not self.degraded:
                logger.warning("rate-limit store unavailable; limiting per instance")
            self.degraded = True
            return await self._charge(self._fallback, client_id, sub, weight)
        if self.degraded:
            logger.warning("rate-limit store recovered; limiting is shared again")
        self.degraded = False
        return decision

    async def _charge(self, store: BucketStore, client_id: str, sub: str, weight: int) -> Decision:
        keyed = [
            ("principal", f"rl#p#{client_id}#{sub}", self.policy.principal),
            ("client", f"rl#c#{client_id}", self.policy.client),
        ]
        outcomes = await asyncio.gather(
            *(self._take(store, name, key, limit, weight) for name, key, limit in keyed),
            return_exceptions=True,
        )
        for outcome in outcomes:
            if isinstance(outcome, BaseException) and not isinstance(
                outcome, StoreUnavailableError
            ):
                raise outcome
        if all(isinstance(o, _Taken) and o.allowed for o in outcomes):
            return self._decision(outcomes)
        await asyncio.gather(
            *(
                self._give_back(store, key, limit, weight)
                for (_, key, limit), outcome in zip(keyed, outcomes, strict=True)
                if isinstance(outcome, _Taken) and outcome.allowed
            )
        )
        failure = next((o for o in outcomes if isinstance(o, StoreUnavailableError)), None)
        if failure is not None:
            raise failure
        return self._decision(outcomes)

    @staticmethod
    def _decision(outcomes: list[_Taken | BaseException]) -> Decision:
        taken = [o for o in outcomes if isinstance(o, _Taken)]
        tighter = max(taken, key=lambda o: (o.retry_after_s, -o.tokens))
        return Decision(
            allowed=all(o.allowed for o in taken),
            retry_after_s=tighter.retry_after_s,
            remaining=tighter.tokens,
            bucket=tighter.bucket,
            reset_s=tighter.reset_s,
        )

    async def _take(
        self, store: BucketStore, name: str, key: str, limit: Limit, weight: int
    ) -> _Taken:
        for _ in range(MAX_ATTEMPTS):
            now_ms = int(self._clock() * 1000)
            seen = await store.get(key)
            tokens = self._refilled(seen, limit, now_ms)
            if tokens < weight:
                return _Taken(
                    name,
                    False,
                    (weight - tokens) / limit.per_second,
                    tokens,
                    self._reset(limit, tokens),
                )
            state = BucketState(tokens - weight, now_ms)
            if await store.put(key, state, seen=seen.updated_at_ms if seen else None):
                return _Taken(name, True, 0, state.tokens, self._reset(limit, state.tokens))
        msg = f"bucket {key} stayed contended"
        raise StoreUnavailableError(msg)

    async def _give_back(self, store: BucketStore, key: str, limit: Limit, weight: int) -> None:
        """Return ``weight`` tokens, best effort: an unreturned token only errs on the safe side."""
        for _ in range(MAX_ATTEMPTS):
            now_ms = int(self._clock() * 1000)
            seen = await store.get(key)
            tokens = min(limit.burst, self._refilled(seen, limit, now_ms) + weight)
            if await store.put(
                key, BucketState(tokens, now_ms), seen=seen.updated_at_ms if seen else None
            ):
                return

    @staticmethod
    def _reset(limit: Limit, tokens: float) -> float:
        return (limit.burst - tokens) / limit.per_second

    @staticmethod
    def _refilled(seen: BucketState | None, limit: Limit, now_ms: int) -> float:
        if seen is None:
            return float(limit.burst)
        elapsed_s = max(0, now_ms - seen.updated_at_ms) / 1000
        return min(limit.burst, seen.tokens + elapsed_s * limit.per_second)
