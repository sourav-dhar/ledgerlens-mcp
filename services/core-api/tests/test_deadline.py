"""core-api honours the gateway's ``X-Request-Deadline`` (resilience LLD §2)."""

import time
from collections.abc import AsyncGenerator, AsyncIterator
from contextlib import asynccontextmanager

import pytest
from httpx import ASGITransport, AsyncClient
from pydantic import SecretStr
from signed import TEST_KEY, SignedAs

from core_api.app import create_app
from core_api.db import Caller
from core_api.deadline import request_deadline
from core_api.settings import Settings
from kosha_domain.ids import IdPrefix, new_id
from kosha_resilience import Deadline

pytestmark = pytest.mark.anyio

DEADLINE = "X-Request-Deadline"


class SpyDatabase:
    """Stands in for the pool and records whether a request reached it."""

    def __init__(self) -> None:
        self.units_of_work = 0
        self.seen: list[Deadline | None] = []

    @asynccontextmanager
    async def unit_of_work(
        self, caller: Caller, *, read_only: bool = False
    ) -> AsyncGenerator[None]:
        del caller, read_only
        self.units_of_work += 1
        self.seen.append(request_deadline.get())
        raise RuntimeError("the spy database serves no queries")
        yield

    async def schema_revision(self) -> str | None:
        return None


@pytest.fixture
async def spy() -> SpyDatabase:
    return SpyDatabase()


@pytest.fixture
async def client(spy: SpyDatabase) -> AsyncIterator[AsyncClient]:
    app = create_app(Settings(internal_signing_keys=SecretStr(TEST_KEY)))
    async with (
        app.router.lifespan_context(app),
        AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test", auth=SignedAs("staff-0042")
        ) as c,
    ):
        app.state.database = spy
        yield c


def in_ms(offset_ms: int) -> str:
    """An ``X-Request-Deadline`` value ``offset_ms`` from now."""
    return str(int(time.time() * 1000) + offset_ms)


CUSTOMER = f"/v1/customers/{new_id(IdPrefix.CUSTOMER)}"


async def test_a_spent_deadline_is_refused_without_touching_the_database(
    client: AsyncClient, spy: SpyDatabase
) -> None:
    response = await client.get(CUSTOMER, headers={DEADLINE: in_ms(-1)})

    assert response.status_code == 504
    assert response.json()["error"]["code"] == "deadline_exceeded"
    assert spy.units_of_work == 0


@pytest.mark.parametrize("path", ["/healthz", "/readyz"])
async def test_probes_are_never_refused_for_a_deadline(client: AsyncClient, path: str) -> None:
    response = await client.get(path, headers={DEADLINE: in_ms(-60_000)})

    assert response.status_code != 504
    assert response.json()["service"] == "core-api"


@pytest.mark.parametrize("value", ["soon", "", "-5", "1.5e12", "0", "9" * 40])
async def test_an_unusable_header_changes_nothing(
    client: AsyncClient, spy: SpyDatabase, value: str
) -> None:
    with pytest.raises(RuntimeError, match="spy database"):
        await client.get(CUSTOMER, headers={DEADLINE: value})

    assert spy.units_of_work == 1


async def test_a_request_without_the_header_reaches_the_database(
    client: AsyncClient, spy: SpyDatabase
) -> None:
    with pytest.raises(RuntimeError, match="spy database"):
        await client.get(CUSTOMER)

    assert spy.units_of_work == 1


async def test_a_deadline_with_time_to_spare_reaches_the_database(
    client: AsyncClient, spy: SpyDatabase
) -> None:
    with pytest.raises(RuntimeError, match="spy database"):
        await client.get(CUSTOMER, headers={DEADLINE: in_ms(5_000)})

    assert spy.units_of_work == 1


async def test_a_deadline_too_near_to_do_any_work_is_refused(
    client: AsyncClient, spy: SpyDatabase
) -> None:
    """The 100 ms margin leaves under the 100 ms a request needs to be worth starting."""
    response = await client.get(CUSTOMER, headers={DEADLINE: in_ms(150)})

    assert response.status_code == 504
    assert spy.units_of_work == 0


async def test_the_database_layer_sees_each_requests_own_deadline(
    client: AsyncClient, spy: SpyDatabase
) -> None:
    header = in_ms(5_000)
    for headers in ({}, {DEADLINE: header}):
        with pytest.raises(RuntimeError, match="spy database"):
            await client.get(CUSTOMER, headers=headers)

    without, with_header = spy.seen
    assert with_header is not None
    assert with_header.at == int(header) / 1000
    assert without is None
    assert request_deadline.get() is None
