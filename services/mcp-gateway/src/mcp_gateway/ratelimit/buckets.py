"""A token bucket kept in a store that can say "someone else wrote first".

The store is a port: one item per bucket, replaced only if nobody has written since it was
read (compare-and-set on ``updated_at_ms``). DynamoDB implements that with a conditional
write, so the gateway needs no transactions and no locks, and any number of instances can
share a bucket.
"""

from dataclasses import dataclass
from typing import Protocol


class StoreUnavailableError(Exception):
    """The store could not be reached, or stayed contended; the caller falls back."""


@dataclass(frozen=True, slots=True)
class BucketState:
    tokens: float
    updated_at_ms: int


@dataclass(frozen=True, slots=True)
class Limit:
    """``per_minute`` tokens refill steadily; at most ``burst`` can be held at once."""

    per_minute: int
    burst: int

    @property
    def per_second(self) -> float:
        return self.per_minute / 60


@dataclass(frozen=True, slots=True)
class Policy:
    principal: Limit
    """Fair share of one verified ``(client_id, sub)``."""
    client: Limit
    """Ceiling of everyone acting through one OAuth client."""


class BucketStore(Protocol):
    async def get(self, key: str) -> BucketState | None:
        """The bucket, or ``None`` if it has never been used (or has expired)."""
        ...

    async def put(self, key: str, state: BucketState, *, seen: int | None) -> bool:
        """Store ``state`` if the bucket is still as it was read: ``seen`` is the
        ``updated_at_ms`` read, or ``None`` if it did not exist. ``False`` on a conflict."""
        ...


class InMemoryStore:
    """Per-process buckets: the fail-soft fallback, and the store tests run against."""

    def __init__(self) -> None:
        self._items: dict[str, BucketState] = {}

    async def get(self, key: str) -> BucketState | None:
        return self._items.get(key)

    async def put(self, key: str, state: BucketState, *, seen: int | None) -> bool:
        current = self._items.get(key)
        if (current.updated_at_ms if current else None) != seen:
            return False
        self._items[key] = state
        return True
