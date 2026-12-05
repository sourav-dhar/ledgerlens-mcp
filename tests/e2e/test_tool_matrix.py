"""Every tool, for every Role, against the real stack and the seeded database.

Who may call what is not restated here: it is read from the same scope tables the gateway
enforces (`TOOL_SCOPES`, `ROLE_SCOPES`), so the matrix cannot agree with a table that is wrong
and a tool added later is expected to answer correctly for each Role. What the run adds over
the in-process tests is that the answers come through the real container, over HTTP, from
real core-api and the 5,000-Customer database.
"""

import json
from typing import Any

import pytest
from e2e_stack import CallerFactory, Seed, mcp
from fastmcp.client.client import CallToolResult
from mcp.types import BlobResourceContents, TextContent, TextResourceContents

from kosha_domain.vocabulary import Classification
from mcp_gateway.auth.scopes import ROLE_KB_CEILING, ROLE_SCOPES, TOOL_SCOPES, Role

pytestmark = pytest.mark.anyio

WRITES = {"raise_dispute", "flag_transaction_for_review"}
"""Calling a write as a Role that may makes it happen; `test_writes.py` does that on purpose."""


def read_arguments(seed: Seed) -> dict[str, dict[str, Any]]:
    return {
        "search_customers": {"cif_number": seed.cif_number},
        "get_customer_profile": {"customer_id": seed.customer_id},
        "get_kyc_status": {"customer_id": seed.customer_id},
        "list_kyc_documents": {"customer_id": seed.customer_id},
        "list_accounts": {"customer_id": seed.customer_id},
        "get_account_summary": {"account_id": seed.account_id},
        "search_transactions": {"account_id": seed.busy_account_id, "limit": 5},
        "get_transaction": {"txn_id": seed.txn_id},
        "get_spending_insights": {"account_id": seed.account_id},
        "list_aml_alerts": {"limit": 5},
        "get_aml_alert": {"alert_id": seed.alert_id},
        "search_knowledge_base": {"query": "structuring"},
        "get_document": {"doc_code": seed.doc_code},
        "get_service_health": {},
        # One of the simulator's synthetic watch-list names (every one is invented).
        "screen_entity": {"name": "Tahir Al Mansoori"},
    }


def error_code(result: CallToolResult) -> str:
    assert result.is_error
    assert result.structured_content is not None
    return result.structured_content["error"]["code"]


def may_read_the_confidential_document(role: Role) -> bool:
    return ROLE_KB_CEILING[role] in {Classification.CONFIDENTIAL, Classification.RESTRICTED}


@pytest.mark.parametrize("tool", sorted(TOOL_SCOPES))
@pytest.mark.parametrize("role", list(Role))
async def test_each_role_gets_the_answer_its_scopes_promise(
    caller: CallerFactory, seed: Seed, role: Role, tool: str
) -> None:
    allowed = TOOL_SCOPES[tool] in ROLE_SCOPES[role]
    if tool in WRITES:
        if allowed:
            pytest.skip("a permitted write happens for real; see test_writes.py")
        arguments: dict[str, Any] = {
            "txn_id": seed.txn_id,
            "idempotency_key": "00000000-0000-4000-8000-000000000000",
            "confirm": True,
        }
        arguments |= {"reason": "e2e", "reason_code": "duplicate"}
    else:
        arguments = read_arguments(seed)[tool]

    async with mcp(caller(role)) as client:
        result = await client.call_tool(tool, arguments, raise_on_error=False)

    if not allowed:
        assert error_code(result) == "forbidden"
    elif tool == "get_document" and not may_read_the_confidential_document(role):
        assert error_code(result) == "not_found"  # above the Role's ceiling: reads as missing
    else:
        assert not result.is_error, result.structured_content
        if tool == "screen_entity":
            # The real simulator answers; a deferral would mean it or its breaker is unwell.
            assert result.structured_content is not None
            assert result.structured_content["status"] == "completed"


async def test_the_customer_a_cif_number_names_is_found(caller: CallerFactory, seed: Seed) -> None:
    async with mcp(caller(Role.SUPPORT_AGENT)) as client:
        result = await client.call_tool("search_customers", {"cif_number": seed.cif_number})

    assert result.structured_content is not None
    assert [c["customer_id"] for c in result.structured_content["customers"]] == [seed.customer_id]


async def test_the_knowledge_base_shows_each_role_only_what_its_ceiling_allows(
    caller: CallerFactory, seed: Seed
) -> None:
    found: dict[str, list[str]] = {}
    for role in Role:
        async with mcp(caller(role)) as client:
            result = await client.call_tool("search_knowledge_base", {"query": "structuring"})
        assert result.structured_content is not None
        found[role.value] = [p["doc_code"] for p in result.structured_content["passages"]]

    for role in Role:
        assert (seed.doc_code in found[role.value]) is may_read_the_confidential_document(role)


async def test_search_pages_through_real_transactions_by_signed_cursor(
    caller: CallerFactory, seed: Seed
) -> None:
    who = caller(Role.ANALYST)
    args = {"account_id": seed.busy_account_id, "limit": 10}
    async with mcp(who) as client:
        first = await client.call_tool("search_transactions", args)
        assert first.structured_content is not None
        cursor = first.structured_content["next_cursor"]
        second = await client.call_tool("search_transactions", {**args, "cursor": cursor})
        tampered = await client.call_tool(
            "search_transactions", {**args, "cursor": cursor[:-4] + "AAAA"}, raise_on_error=False
        )
    async with mcp(caller(Role.ANALYST)) as other:
        stolen = await other.call_tool(
            "search_transactions", {**args, "cursor": cursor}, raise_on_error=False
        )

    assert second.structured_content is not None
    page_one = [t["txn_id"] for t in first.structured_content["items"]]
    page_two = [t["txn_id"] for t in second.structured_content["items"]]
    assert len(page_one) == len(page_two) == 10
    assert not set(page_one) & set(page_two)
    assert error_code(tampered) == "invalid_argument"
    assert error_code(stolen) == "invalid_argument"  # a cursor belongs to whoever it was issued to


async def test_personal_data_is_masked_by_role_on_real_rows(
    caller: CallerFactory, seed: Seed
) -> None:
    async with mcp(caller(Role.ANALYST)) as client:
        masked = await client.call_tool("get_customer_profile", {"customer_id": seed.customer_id})
    async with mcp(caller(Role.COMPLIANCE_OFFICER)) as client:
        revealed = await client.call_tool("get_customer_profile", {"customer_id": seed.customer_id})

    assert masked.structured_content is not None
    assert revealed.structured_content is not None
    assert masked.structured_content["mobile"] == "******" + seed.mobile[-4:]
    assert revealed.structured_content["mobile"] == seed.mobile


async def test_a_pan_is_revealed_only_on_request_and_only_to_kyc_pii(
    caller: CallerFactory, seed: Seed
) -> None:
    async with mcp(caller(Role.ANALYST)) as client:
        masked = await client.call_tool("get_kyc_status", {"customer_id": seed.customer_id})
        refused = await client.call_tool(
            "get_kyc_status",
            {"customer_id": seed.customer_id, "reveal_pan": True},
            raise_on_error=False,
        )
    async with mcp(caller(Role.COMPLIANCE_OFFICER)) as client:
        status = await client.call_tool("get_kyc_status", {"customer_id": seed.customer_id})
        revealed = await client.call_tool(
            "get_kyc_status", {"customer_id": seed.customer_id, "reveal_pan": True}
        )

    assert masked.structured_content is not None
    assert status.structured_content is not None
    assert revealed.structured_content is not None
    assert masked.structured_content["pan"] == "******" + seed.pan_last4
    assert status.structured_content["pan"] == "******" + seed.pan_last4
    assert revealed.structured_content["pan"].endswith(seed.pan_last4)
    assert len(revealed.structured_content["pan"]) == 10
    assert "*" not in revealed.structured_content["pan"]
    assert error_code(refused) == "forbidden"


def text_of(contents: list[TextResourceContents | BlobResourceContents]) -> str:
    [only] = contents
    assert isinstance(only, TextResourceContents)
    return only.text


async def test_resources_and_prompts_come_through_the_container(
    caller: CallerFactory, seed: Seed
) -> None:
    async with mcp(caller(Role.ANALYST)) as client:
        tool = await client.call_tool("get_customer_profile", {"customer_id": seed.customer_id})
        resource = await client.read_resource(f"customer://{seed.customer_id}")
        document = await client.read_resource(f"kb://compliance/{seed.doc_code}")
        prompt = await client.get_prompt("kyc_periodic_review", {"customer_id": seed.customer_id})

    [message] = prompt.messages
    assert isinstance(message.content, TextContent)
    assert json.loads(text_of(resource)) == tool.structured_content
    assert json.loads(text_of(document))["doc_code"] == seed.doc_code
    assert seed.customer_id in message.content.text
