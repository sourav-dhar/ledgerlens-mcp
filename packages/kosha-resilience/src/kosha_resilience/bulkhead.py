"""A cap on concurrent calls to one dependency (resilience LLD §5)."""

from collections.abc import Awaitable, Callable

from kosha_resilience.errors import BulkheadFull


class Bulkhead:
    """Admits at most ``limit`` calls at once; the next is refused at once, never queued."""

    def __init__(self, name: str, *, limit: int) -> None:
        self.name = name
        self._limit = limit
        self._in_flight = 0

    @property
    def limit(self) -> int:
        return self._limit

    @property
    def in_flight(self) -> int:
        return self._in_flight

    async def run[T](self, call: Callable[[], Awaitable[T]]) -> T:
        if self._in_flight >= self._limit:
            msg = f"all {self._limit} slots for {self.name} are in use"
            raise BulkheadFull(msg)
        self._in_flight += 1
        try:
            return await call()
        finally:
            self._in_flight -= 1
