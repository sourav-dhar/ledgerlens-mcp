"""The daily spend is one row per UTC day in ``ops.embedding_spend``, shared by every instance
of core-api and the ingest worker, each writing as its own role."""

import asyncio
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from datetime import date

import psycopg
import pytest

from kosha_embeddings import PostgresSpendLedger

pytestmark = [pytest.mark.integration, pytest.mark.anyio]


def _ledger(url: str, role: str) -> PostgresSpendLedger:
    @asynccontextmanager
    async def connect() -> AsyncGenerator[psycopg.AsyncConnection]:
        async with await psycopg.AsyncConnection.connect(url) as conn:
            yield conn

    return PostgresSpendLedger(connect=connect, role=role)


@pytest.mark.parametrize("role", ["kosha_app", "kosha_ingest"])
async def test_spend_adds_up_per_day_for_either_role(api_database_url: str, role: str) -> None:
    ledger = _ledger(api_database_url, role)
    day = date(2031, 1, {"kosha_app": 1, "kosha_ingest": 2}[role])

    await ledger.add(day, 1_200)
    await ledger.add(day, 800)

    assert await ledger.spent(day) == 2_000
    assert await ledger.spent(date(2031, 1, 3)) == 0


async def test_concurrent_additions_are_not_lost(api_database_url: str) -> None:
    ledger = _ledger(api_database_url, "kosha_app")
    day = date(2031, 2, 1)

    await asyncio.gather(*(ledger.add(day, 10) for _ in range(20)))

    assert await ledger.spent(day) == 200


@pytest.mark.parametrize("role", ["kosha_app", "kosha_ingest"])
def test_no_request_role_can_lower_the_day_s_spend(api_database_url: str, role: str) -> None:
    with psycopg.connect(api_database_url) as conn:
        conn.execute("SELECT set_config('role', %s, false)", [role])

        with pytest.raises(psycopg.errors.InsufficientPrivilege):
            conn.execute("UPDATE ops.embedding_spend SET tokens = 0")


@pytest.mark.parametrize("role", ["kosha_app", "kosha_ingest"])
def test_spend_cannot_be_added_negatively(api_database_url: str, role: str) -> None:
    with psycopg.connect(api_database_url) as conn:
        conn.execute("SELECT set_config('role', %s, false)", [role])

        with pytest.raises(psycopg.errors.RaiseException):
            conn.execute("SELECT ops.add_embedding_spend('2031-03-01', -5)")
