"""A clock the test advances by hand, so time-dependent behaviour never waits."""

# 2026-01-01T00:00:00Z: any fixed instant would do; a real-looking one reads better in failures.
START = 1_767_225_600.0


class FakeClock:
    """A callable returning the current time in epoch seconds, moved only by ``advance``."""

    def __init__(self, start: float = START) -> None:
        self.now = start
        self.sleeps: list[float] = []

    def __call__(self) -> float:
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += seconds

    async def sleep(self, seconds: float) -> None:
        """Stands in for ``asyncio.sleep``: records the pause and moves time forward by it."""
        self.sleeps.append(seconds)
        self.advance(seconds)
