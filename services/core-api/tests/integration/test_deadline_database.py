"""The request deadline shortens the statement timeout of the transaction it governs."""

import time
from collections.abc import Generator
from contextlib import contextmanager

import pytest
from psycopg import errors

from core_api.db import Caller, Database
from core_api.deadline import request_deadline
from core_api.errors import DeadlineExceededError, from_database_error
from core_api.settings import Settings
from kosha_resilience import Deadline

pytestmark = [pytest.mark.integration, pytest.mark.anyio]

STAFF = Caller(actor="staff-0042")

_SHOW_TIMEOUT = "SELECT current_setting('statement_timeout') AS timeout"


@contextmanager
def deadline_in(seconds: float) -> Generator[None]:
    token = request_deadline.set(Deadline.after(seconds))
    try:
        yield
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
