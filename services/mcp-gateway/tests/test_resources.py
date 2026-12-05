"""The `customer://` resource: the same data as `get_customer_profile`, behind the same gates.

A resource read must not be a way around anything a tool call is held to: the scope check,
masking by Role, the structured error with a trace ID, and the audit record. Each is proved
here through the in-memory client, and the answers are compared with the tool's own.
"""

import json
from typing import Any

import pytest
from fastmcp import Client
from fastmcp.server.auth import AccessToken
from gateway_harness import FakeCoreApi, access_token, core_api_error, gateway
from mcp import MCPError
from mcp.types import BlobResourceContents, TextResourceContents
from sample_data import customer_profile

from core_api.schemas.audit import AuditRecord
from kosha_domain.ids import IdPrefix, new_id
from mcp_gateway.auth.scopes import ROLE_SCOPES, Role, Scope

pytestmark = pytest.mark.anyio

CUSTOMER_ID = new_id(IdPrefix.CUSTOMER)
URI = f"customer://{CUSTOMER_ID}"


@pytest.fixture
def core() -> FakeCoreApi:
    return FakeCoreApi({f"GET /v1/customers/{CUSTOMER_ID}": customer_profile(CUSTOMER_ID)})


def body(contents: list[TextResourceContents | BlobResourceContents]) -> dict[str, Any]:
    [only] = contents
    assert isinstance(only, TextResourceContents)
    return json.loads(only.text)


async def read(core: FakeCoreApi, token: AccessToken | None, uri: str) -> dict[str, Any]:
    async with Client(gateway(core, token)) as client:
        return body(await client.read_resource(uri))


async def refused(core: FakeCoreApi, token: AccessToken | None, uri: str) -> dict[str, Any]:
    """The error body a refused read carries: the same shape as a tool's."""
    async with Client(gateway(core, token)) as client:
        with pytest.raises(MCPError) as caught:
            await client.read_resource(uri)
    return json.loads(caught.value.message)["error"]


@pytest.mark.parametrize("role", list(Role))
async def test_the_resource_is_the_tools_profile_masked_the_same_way(
    core: FakeCoreApi, role: Role
) -> None:
    async with Client(gateway(core, access_token(role))) as client:
        tool = await client.call_tool("get_customer_profile", {"customer_id": CUSTOMER_ID})
        resource = body(await client.read_resource(URI))

    assert resource == tool.structured_content


async def test_a_customer_core_api_does_not_know_is_not_found(core: FakeCoreApi) -> None:
    core.route(f"GET /v1/customers/{CUSTOMER_ID}", core_api_error(404, "not_found"))

    error = await refused(core, access_token(Role.ANALYST), URI)

    assert error["code"] == "not_found"
    assert error["trace_id"]


async def test_a_malformed_identifier_is_refused_before_core_api_is_called(
    core: FakeCoreApi,
) -> None:
    error = await refused(core, access_token(Role.ANALYST), "customer://not-an-id")

    assert error["code"] == "invalid_argument"
    assert core.requests == []


async def test_a_caller_without_the_scope_is_forbidden_and_core_api_is_not_called(
    core: FakeCoreApi,
) -> None:
    token = access_token(Role.ANALYST, scopes=ROLE_SCOPES[Role.ANALYST] - {Scope.CUSTOMERS_READ})

    error = await refused(core, token, URI)

    assert error["code"] == "forbidden"
    assert core.requests == []


async def test_a_read_with_no_verified_identity_is_unauthenticated(core: FakeCoreApi) -> None:
    error = await refused(core, None, URI)

    assert error["code"] == "unauthenticated"
    assert core.requests == []


async def test_an_unexpected_failure_is_masked_down_to_a_trace_id(core: FakeCoreApi) -> None:
    core.route(f"GET /v1/customers/{CUSTOMER_ID}", core_api_error(200, "x"))  # not a profile

    error = await refused(core, access_token(Role.ANALYST), URI)

    assert error["code"] == "internal"
    assert error["trace_id"]


async def test_a_read_is_audited_like_a_tool_call(core: FakeCoreApi) -> None:
    await read(core, access_token(Role.ANALYST), URI)

    [request] = core.audit_requests
    record = AuditRecord.model_validate_json(request.content)
    assert record.tool_name == "resource:customer"
    assert record.resource_ids == [CUSTOMER_ID]
    assert (record.outcome, record.error_code) == ("success", None)
    assert record.roles == ["analyst"]


async def test_a_refused_read_is_audited_as_denied(core: FakeCoreApi) -> None:
    token = access_token(Role.ANALYST, scopes=frozenset())

    await refused(core, token, URI)

    [request] = core.audit_requests
    record = AuditRecord.model_validate_json(request.content)
    assert (record.tool_name, record.outcome, record.error_code) == (
        "resource:customer",
        "denied",
        "forbidden",
    )


async def test_the_resource_is_listed_as_a_template() -> None:
    async with Client(gateway(FakeCoreApi(), access_token())) as client:
        templates = await client.list_resource_templates()

    assert "customer://{customer_id}" in {t.uri_template for t in templates}
