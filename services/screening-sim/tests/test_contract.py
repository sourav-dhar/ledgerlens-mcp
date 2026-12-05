"""The HTTP contract is a reviewed snapshot: any change to it shows up as a diff."""

from typing import Any

import pytest
from httpx import ASGITransport, AsyncClient
from syrupy.assertion import SnapshotAssertion
from syrupy.extensions.json import JSONSnapshotExtension

from screening_sim.app import create_app
from screening_sim.settings import Settings

pytestmark = pytest.mark.anyio


async def _openapi(settings: Settings) -> dict[str, Any]:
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


async def test_the_contract_documents_the_errors_it_sends_and_only_those() -> None:
    document = await _openapi(Settings(chaos_admin_enabled=True))
    paths = document["paths"]
    error_ref = {"$ref": "#/components/schemas/ErrorResponse"}

    def schema_of(path: str, method: str, status: str) -> object:
        return paths[path][method]["responses"][status]["content"]["application/json"]["schema"]

    assert schema_of("/v1/screen", "post", "400") == error_ref
    assert schema_of("/v1/screen", "post", "503") == error_ref
    assert schema_of("/admin/chaos", "put", "400") == error_ref
    for path, operations in paths.items():
        for method, operation in operations.items():
            assert "422" not in operation["responses"], f"{method} {path} documents a 422"
    schemas = document["components"]["schemas"]
    assert "HTTPValidationError" not in schemas
    assert "ValidationError" not in schemas
    assert schemas["ErrorResponse"]["properties"]["error"] == {
        "$ref": "#/components/schemas/ErrorBody"
    }
