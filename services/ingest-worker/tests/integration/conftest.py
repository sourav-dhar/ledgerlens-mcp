"""core-api on the shared scratch database: ingestion's effects are observed through it."""

from collections.abc import AsyncIterator, Iterator

import psycopg
import pytest
from httpx import ASGITransport, AsyncClient
from signed import SignedAs

from core_api.app import create_app
from core_api.settings import Settings


@pytest.fixture
async def api(api_settings: Settings) -> AsyncIterator[AsyncClient]:
    app = create_app(api_settings)
    async with (
        app.router.lifespan_context(app),
        AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test",
            auth=SignedAs("compliance-1", "restricted"),
        ) as client,
    ):
        yield client


@pytest.fixture
def writer(api_database_url: str) -> Iterator[psycopg.Connection]:
    """The connection ingestion writes through; it sets its own role per transaction."""
    with psycopg.connect(api_database_url) as conn:
        yield conn
