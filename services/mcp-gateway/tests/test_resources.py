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
from sample_data import customer_profile, sop_document

from core_api.schemas.audit import AuditRecord
from kosha_domain.ids import IdPrefix, new_id
from kosha_domain.signing import KB_CEILING
from mcp_gateway.auth.scopes import ROLE_KB_CEILING, ROLE_SCOPES, Role, Scope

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


# --- kb://{department}/{doc_code}

DOC_CODE = "CMP-SOP-004"
KB_URI = f"kb://compliance/{DOC_CODE}"
MAX_RESULT_BYTES = 12 * 1024


@pytest.fixture
def kb() -> FakeCoreApi:
    sop = sop_document("1. Purpose: monitor every Transaction.", "2. Escalate to the MLRO.")
    return FakeCoreApi({f"GET /v1/kb/documents/{DOC_CODE}": sop})


async def test_a_document_resource_is_the_tools_document(kb: FakeCoreApi) -> None:
    async with Client(gateway(kb, access_token(Role.ANALYST))) as client:
        tool = await client.call_tool("get_document", {"doc_code": DOC_CODE})
        resource = body(await client.read_resource(KB_URI))

    assert resource == tool.structured_content
    assert "reference material" in resource["notice"]


@pytest.mark.parametrize("role", list(Role))
async def test_each_role_reads_a_document_under_its_own_ceiling(
    kb: FakeCoreApi, role: Role
) -> None:
    await read(kb, access_token(role), KB_URI)

    assert kb.last.headers[KB_CEILING] == ROLE_KB_CEILING[role].value


async def test_a_document_asked_for_under_the_wrong_department_is_not_found(
    kb: FakeCoreApi,
) -> None:
    error = await refused(kb, access_token(Role.ANALYST), f"kb://engineering/{DOC_CODE}")

    assert error["code"] == "not_found"


async def test_a_document_core_api_hides_is_not_found(kb: FakeCoreApi) -> None:
    kb.route(f"GET /v1/kb/documents/{DOC_CODE}", core_api_error(404, "not_found"))

    error = await refused(kb, access_token(Role.DEMO_READONLY), KB_URI)

    assert error["code"] == "not_found"


@pytest.mark.parametrize(
    "uri",
    [
        "kb://compliance/not-a-code",
        "kb://nowhere/CMP-SOP-004",
        f"{KB_URI}?from_chunk=abc",
        f"{KB_URI}?from_chunk=-1",
        f"{KB_URI}?version=latest",
    ],
)
async def test_a_malformed_document_uri_is_refused_before_core_api_is_called(
    kb: FakeCoreApi, uri: str
) -> None:
    error = await refused(kb, access_token(Role.ANALYST), uri)

    assert error["code"] == "invalid_argument"
    assert kb.requests == []


async def test_a_long_document_is_read_a_window_at_a_time() -> None:
    chunks = [f"chunk {i}: " + "x" * 5000 for i in range(6)]
    core = FakeCoreApi({f"GET /v1/kb/documents/{DOC_CODE}": sop_document(*chunks)})

    first = await read(core, access_token(Role.ANALYST), KB_URI)
    second = await read(
        core, access_token(Role.ANALYST), f"{KB_URI}?from_chunk={first['next_chunk']}"
    )

    assert len(json.dumps(first).encode()) <= MAX_RESULT_BYTES
    assert 0 < len(first["chunks"]) < 6
    assert second["chunks"][0]["chunk_index"] == first["next_chunk"]


async def test_a_version_is_passed_on_to_core_api(kb: FakeCoreApi) -> None:
    await read(kb, access_token(Role.ANALYST), f"{KB_URI}?version=2.0")

    assert kb.last.url.params["version"] == "2.0"


async def test_a_caller_without_kb_read_cannot_read_a_document(kb: FakeCoreApi) -> None:
    token = access_token(Role.ANALYST, scopes=ROLE_SCOPES[Role.ANALYST] - {Scope.KB_READ})

    error = await refused(kb, token, KB_URI)

    assert error["code"] == "forbidden"
    assert kb.requests == []


async def test_a_document_read_is_audited(kb: FakeCoreApi) -> None:
    await read(kb, access_token(Role.ANALYST), KB_URI)

    [request] = kb.audit_requests
    record = AuditRecord.model_validate_json(request.content)
    assert (record.tool_name, record.outcome) == ("resource:kb", "success")


async def test_the_document_resource_is_listed_as_a_template() -> None:
    async with Client(gateway(FakeCoreApi(), access_token())) as client:
        templates = await client.list_resource_templates()

    assert any(t.uri_template.startswith("kb://{department}/{doc_code}") for t in templates)
