"""A hanging request ends when its client goes away, observed against a real uvicorn server.

`ASGITransport` runs the app inside the caller's task, so it cannot show a disconnect; this
is the one place a real socket is worth its cost.
"""

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

import anyio
import httpx
import pytest
import uvicorn

from screening_sim.app import create_app
from screening_sim.settings import Settings

pytestmark = pytest.mark.anyio


class HangProbe:
    """An injected sleep that reports when it started and that it was cancelled."""

    def __init__(self) -> None:
        self.started = anyio.Event()
        self.cancelled = anyio.Event()

    async def __call__(self, seconds: float) -> None:
        del seconds
        self.started.set()
        try:
            await anyio.sleep_forever()
        finally:
            self.cancelled.set()


@asynccontextmanager
async def serving(probe: HangProbe) -> AsyncGenerator[httpx.AsyncClient]:
    app = create_app(Settings(chaos_admin_enabled=True), sleep=probe)
    config = uvicorn.Config(
        app,
        host="127.0.0.1",
        port=0,
        log_level="warning",
        lifespan="off",
        timeout_graceful_shutdown=1,  # a regression fails the test instead of hanging it
    )
    server = uvicorn.Server(config)
    async with anyio.create_task_group() as tasks:
        tasks.start_soon(server.serve)
        with anyio.fail_after(5):
            while not server.started:  # noqa: ASYNC110 - uvicorn offers no readiness event
                await anyio.sleep(0.01)
        [listener] = server.servers[0].sockets
        base_url = f"http://127.0.0.1:{listener.getsockname()[1]}"
        try:
            async with httpx.AsyncClient(base_url=base_url) as client:
                yield client
        finally:
            server.should_exit = True


async def test_a_hung_request_is_released_when_the_client_disconnects() -> None:
    probe = HangProbe()
    async with serving(probe) as client:
        await client.put("/admin/chaos", json={"hang": True})
        with anyio.move_on_after(0.5) as gave_up:
            await client.post("/v1/screen", json={"name": "Aarav Menon"})

        assert probe.started.is_set()  # the server was hanging the request...
        assert gave_up.cancelled_caught  # ...and the client walked away
        with anyio.fail_after(3):
            await probe.cancelled.wait()  # the server noticed and stopped waiting
