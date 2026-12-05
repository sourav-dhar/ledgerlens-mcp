"""The request deadline shortens the statement timeout of the transaction it governs."""

import time
from collections.abc import AsyncGenerator, Generator
from contextlib import asynccontextmanager, contextmanager

import anyio
import pytest
from psycopg import errors

from core_api.budget import request_deadline
from core_api.db import Caller, Database
from core_api.errors import DeadlineExceededError, UnavailableError, from_database_error
from core_api.settings import Settings
from kosha_resilience import Deadline

pytestmark = [pytest.mark.integration, pytest.mark.anyio]

STAFF = Caller(actor="staff-0042")

_SHOW_TIMEOUT = "SELECT current_setting('statement_timeout') AS timeout"


@contextmanager
def deadline_in(seconds: float) -> Generator[Deadline]:
    deadline = Deadline.after(seconds)
    token = request_deadline.set(deadline)
    try:
        yield deadline
    finally:
        request_deadline.reset(token)


@contextmanager
def deadline_with_remaining(seconds: float) -> Generator[None]:
    """A deadline whose clock stands still, so the remaining budget is exact."""
    token = request_deadline.set(Deadline(at=1_000.0 + seconds, clock=lambda: 1_000.0))
    try:
        yield
    finally:
        request_deadline.reset(token)


async def timeout_of_next_unit(database: Database) -> str:
    async with database.unit_of_work(STAFF, read_only=True) as conn:
        row = await (await conn.execute(_SHOW_TIMEOUT)).fetchone()
    assert row is not None
    return str(row["timeout"])


async def test_without_a_deadline_the_statement_timeout_is_the_configured_cap(
    database: Database,
) -> None:
    assert await timeout_of_next_unit(database) == "3s"


async def test_a_deadline_shortens_the_statement_timeout_by_the_response_margin(
    database: Database,
) -> None:
    with deadline_with_remaining(2.5):
        assert await timeout_of_next_unit(database) == "2400ms"


async def test_a_deadline_further_off_than_the_cap_leaves_the_cap(database: Database) -> None:
    with deadline_with_remaining(60.0):
        assert await timeout_of_next_unit(database) == "3s"


async def test_the_shortened_timeout_ends_with_its_transaction(api_settings: Settings) -> None:
    database = Database.from_settings(api_settings.model_copy(update={"db_pool_max_size": 1}))
    await database.open()
    try:
        with deadline_with_remaining(1.1):
            assert await timeout_of_next_unit(database) == "1s"
        assert await timeout_of_next_unit(database) == "3s"  # the same pooled connection
    finally:
        await database.close()


async def test_a_statement_outliving_the_deadline_is_a_deadline_error(database: Database) -> None:
    started = time.monotonic()
    with deadline_in(0.5), pytest.raises(errors.QueryCanceled) as caught:
        async with database.unit_of_work(STAFF, read_only=True) as conn:
            await conn.execute("SELECT pg_sleep(5)")

    assert isinstance(from_database_error(caught.value), DeadlineExceededError)
    assert time.monotonic() - started < 2


async def test_a_deadline_spent_before_the_unit_starts_is_a_deadline_error(
    database: Database,
) -> None:
    with deadline_in(0.05), pytest.raises(DeadlineExceededError):
        async with database.unit_of_work(STAFF, read_only=True):
            pytest.fail("no work should start once the budget is spent")


async def test_the_timeout_is_whole_milliseconds_of_the_configured_cap(
    api_settings: Settings,
) -> None:
    database = Database.from_settings(
        api_settings.model_copy(update={"db_statement_timeout_ms": 1003})
    )
    await database.open()
    try:
        assert await timeout_of_next_unit(database) == "1003ms"
        with deadline_with_remaining(60.0):
            assert await timeout_of_next_unit(database) == "1003ms"
        with deadline_with_remaining(0.2515):
            assert await timeout_of_next_unit(database) == "151ms"
    finally:
        await database.close()


@asynccontextmanager
async def only_connection_held(
    api_settings: Settings, *, for_s: float, pool_timeout_s: float = 2.0
) -> AsyncGenerator[Database]:
    """A one-connection pool whose connection is busy for ``for_s`` from now."""
    settings = api_settings.model_copy(
        update={"db_pool_max_size": 1, "db_pool_timeout_s": pool_timeout_s}
    )
    database = Database.from_settings(settings)
    await database.open()
    held = anyio.Event()

    async def hold() -> None:
        async with database.unit_of_work(STAFF):
            held.set()
            await anyio.sleep(for_s)

    try:
        async with anyio.create_task_group() as tasks:
            tasks.start_soon(hold)
            await held.wait()
            yield database
    finally:
        await database.close()


async def test_a_spent_deadline_takes_no_connection(api_settings: Settings) -> None:
    async with only_connection_held(api_settings, for_s=1.0) as database:
        started = time.monotonic()
        with deadline_in(-1.0), pytest.raises(DeadlineExceededError):
            async with database.unit_of_work(STAFF):
                pytest.fail("no work should start once the budget is spent")
        assert time.monotonic() - started < 0.3  # it did not queue for the busy connection


async def test_time_spent_waiting_for_a_connection_comes_off_the_statement_timeout(
    api_settings: Settings,
) -> None:
    """The total stays inside the deadline, though the connection arrives 0.7 s into 1.5 s."""
    async with only_connection_held(api_settings, for_s=0.7) as database:
        with deadline_in(1.5) as deadline:
            with pytest.raises(errors.QueryCanceled):
                async with database.unit_of_work(STAFF, read_only=True) as conn:
                    await conn.execute("SELECT pg_sleep(5)")
            assert time.time() <= deadline.at


async def test_a_deadline_that_ends_the_wait_for_a_connection_is_a_deadline_error(
    api_settings: Settings,
) -> None:
    async with only_connection_held(api_settings, for_s=1.5) as database:
        with deadline_in(0.5), pytest.raises(DeadlineExceededError):
            async with database.unit_of_work(STAFF):
                pytest.fail("the connection never came free")


async def test_without_a_deadline_the_wait_for_a_connection_is_still_unavailable(
    api_settings: Settings,
) -> None:
    async with only_connection_held(api_settings, for_s=1.0, pool_timeout_s=0.2) as database:
        with pytest.raises(Exception) as caught:  # noqa: PT011 — the type is the assertion
            async with database.unit_of_work(STAFF):
                pass

    assert isinstance(from_database_error(caught.value), UnavailableError)
