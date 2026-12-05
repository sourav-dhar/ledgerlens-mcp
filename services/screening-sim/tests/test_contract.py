"""The HTTP contract is a reviewed snapshot: any change to it shows up as a diff."""

import pytest
from httpx import ASGITransport, AsyncClient
from syrupy.assertion import SnapshotAssertion
from syrupy.extensions.json import JSONSnapshotExtension

from screening_sim.app import create_app
from screening_sim.settings import Settings

pytestmark = pytest.mark.anyio


async def _openapi(settings: Settings) -> dict[str, object]:
    app = create_app(settings)
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        document = (await client.get("/openapi.json")).json()
    del document["info"]["version"]  # bumped by every release, not a contract change
    return document


async def test_the_openapi_contract_is_unchanged(snapshot: SnapshotAssertion) -> None:
    assert await _openapi(Settings()) == snapshot(extension_class=JSONSnapshotExtension)


async def test_the_openapi_contract_with_the_chaos_admin_enabled_is_unchanged(
    snapshot: SnapshotAssertion,
) -> None:
    document = await _openapi(Settings(chaos_admin_enabled=True))

    assert document == snapshot(extension_class=JSONSnapshotExtension)
