"""The rate-limit policy (ADR 0015, resilience LLD §6): token buckets, weights, fairness.

Everything here runs against the in-memory store with a clock the test moves by hand, so a
minute of refill takes no time. The store adapters have their own tests.
"""

import pytest

from mcp_gateway.ratelimit import (
    BucketState,
    InMemoryStore,
    Limit,
    Policy,
    RateLimiter,
    StoreUnavailableError,
)

pytestmark = pytest.mark.anyio

POLICY = Policy(
    principal=Limit(per_minute=60, burst=20),
    client=Limit(per_minute=300, burst=100),
)


class Clock:
    def __init__(self) -> None:
        self.now = 1_800_000_000.0

    def __call__(self) -> float:
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += seconds


@pytest.fixture
def clock() -> Clock:
    return Clock()


@pytest.fixture
def limiter(clock: Clock) -> RateLimiter:
    return RateLimiter(InMemoryStore(), POLICY, clock=clock)


async def take(limiter: RateLimiter, *, weight: int = 1, sub: str = "staff-1") -> bool:
    return (await limiter.take(client_id="console", sub=sub, weight=weight)).allowed


async def test_a_principal_may_burst_to_its_capacity_then_must_wait(limiter: RateLimiter) -> None:
    results = [await take(limiter) for _ in range(20)]
    refused = await limiter.take(client_id="console", sub="staff-1", weight=1)

    assert results == [True] * 20
    assert not refused.allowed
    assert refused.retry_after_s == pytest.approx(1.0)


async def test_tokens_refill_with_time_but_never_past_the_burst(
    limiter: RateLimiter, clock: Clock
) -> None:
    for _ in range(20):
        await take(limiter)

    clock.advance(5)
    after_five_seconds = [await take(limiter) for _ in range(6)]
    clock.advance(3600)
    after_an_hour = [await take(limiter) for _ in range(21)]

    assert after_five_seconds == [True] * 5 + [False]
    assert after_an_hour == [True] * 20 + [False]


async def test_a_costly_call_takes_more_tokens_and_waits_longer(limiter: RateLimiter) -> None:
    results = [await take(limiter, weight=5) for _ in range(4)]
    refused = await limiter.take(client_id="console", sub="staff-1", weight=5)

    assert results == [True] * 4
    assert not refused.allowed
    assert refused.retry_after_s == pytest.approx(5.0)


async def test_one_principal_running_dry_does_not_starve_another(limiter: RateLimiter) -> None:
    for _ in range(25):
        await take(limiter, sub="greedy")

    assert await take(limiter, sub="polite")


async def test_everyone_behind_one_client_shares_its_ceiling(limiter: RateLimiter) -> None:
    # Six principals at their full burst of 20 would be 120 calls; the client allows 100.
    allowed = 0
    for n in range(6):
        for _ in range(20):
            allowed += await take(limiter, sub=f"staff-{n}")
    refused = await limiter.take(client_id="console", sub="staff-fresh", weight=1)

    assert allowed == 100
    assert not refused.allowed
    assert refused.retry_after_s == pytest.approx(0.2)


async def test_another_client_has_its_own_ceiling(limiter: RateLimiter) -> None:
    for n in range(6):
        for _ in range(20):
            await take(limiter, sub=f"staff-{n}")

    elsewhere = await limiter.take(client_id="other-app", sub="staff-fresh", weight=1)

    assert elsewhere.allowed


async def test_a_call_refused_by_the_client_ceiling_costs_the_principal_nothing(
    limiter: RateLimiter, clock: Clock
) -> None:
    for n in range(5):
        for _ in range(20):
            await take(limiter, sub=f"staff-{n}")  # the client's 100 tokens are gone
    for _ in range(3):
        assert not await take(limiter, sub="waiting")

    clock.advance(4)  # the client refills 20 tokens
    waiting = [await take(limiter, sub="waiting") for _ in range(21)]

    assert waiting == [True] * 20 + [False]


class FlakyStore(InMemoryStore):
    """A shared store that can be taken down, or made to lose every compare-and-set race."""

    def __init__(self) -> None:
        super().__init__()
        self.down = False
        self.always_conflicts = False

    async def get(self, key: str) -> BucketState | None:
        if self.down:
            msg = "the store is down"
            raise StoreUnavailableError(msg)
        return await super().get(key)

    async def put(self, key: str, state: BucketState, *, seen: int | None) -> bool:
        if self.always_conflicts:
            return False
        return await super().put(key, state, seen=seen)


async def test_when_the_shared_store_is_down_each_instance_keeps_limiting_by_itself(
    clock: Clock,
) -> None:
    store = FlakyStore()
    store.down = True
    limiter = RateLimiter(store, POLICY, clock=clock)

    results = [await take(limiter) for _ in range(21)]

    assert results == [True] * 20 + [False]
    assert limiter.degraded


async def test_the_shared_buckets_are_used_again_once_the_store_recovers(clock: Clock) -> None:
    store = FlakyStore()
    limiter = RateLimiter(store, POLICY, clock=clock)
    store.down = True
    await take(limiter)
    assert limiter.degraded

    store.down = False
    await take(limiter)

    assert not limiter.degraded
    assert (await store.get("rl#p#console#staff-1")) is not None


async def test_a_bucket_that_stays_contended_is_treated_as_unavailable(clock: Clock) -> None:
    store = FlakyStore()
    store.always_conflicts = True
    limiter = RateLimiter(store, POLICY, clock=clock)

    results = [await take(limiter) for _ in range(21)]

    assert results == [True] * 20 + [False]
    assert limiter.degraded
