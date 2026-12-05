import asyncio

import pytest

from kosha_resilience.bulkhead import Bulkhead
from kosha_resilience.errors import BulkheadFull

pytestmark = pytest.mark.anyio


async def test_it_admits_up_to_its_limit_and_refuses_the_next_without_queueing() -> None:
    bulkhead = Bulkhead("core-api", limit=2)
    gate = asyncio.Event()
    reached = 0

    async def slow() -> str:
        nonlocal reached
        reached += 1
        await gate.wait()
        return "ok"

    admitted = [asyncio.create_task(bulkhead.run(slow)) for _ in range(2)]
    await asyncio.sleep(0)
    assert bulkhead.in_flight == 2

    with pytest.raises(BulkheadFull):
        await bulkhead.run(slow)
    assert reached == 2  # the refused call never started, and is not waiting for a slot

    gate.set()
    assert await asyncio.gather(*admitted) == ["ok", "ok"]
    assert bulkhead.in_flight == 0


async def test_a_slot_is_given_back_when_the_call_raises() -> None:
    bulkhead = Bulkhead("core-api", limit=1)

    async def broken() -> str:
        msg = "downstream failed"
        raise ConnectionError(msg)

    async def healthy() -> str:
        return "ok"

    with pytest.raises(ConnectionError):
        await bulkhead.run(broken)

    assert bulkhead.in_flight == 0
    assert await bulkhead.run(healthy) == "ok"


async def test_a_slot_is_given_back_when_the_call_is_cancelled() -> None:
    bulkhead = Bulkhead("core-api", limit=1)

    async def hangs() -> str:
        await asyncio.sleep(3600)
        return "never"

    async def healthy() -> str:
        return "ok"

    task = asyncio.create_task(bulkhead.run(hangs))
    await asyncio.sleep(0)
    assert bulkhead.in_flight == 1

    task.cancel()
    with pytest.raises(asyncio.CancelledError):
        await task

    assert bulkhead.in_flight == 0
    assert await bulkhead.run(healthy) == "ok"
