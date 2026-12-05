"""Resources end to end: the same rows, ceilings and audit trail as the tools, on real Postgres.

Unit tests prove a resource read goes through the gates a tool call does; these prove what
the gates do on real rows: a profile masked by Role, a Document above the Role's ceiling
neither found nor readable, a long Document read to its last chunk by URI, and a read that
leaves its audit record.
"""

import json
from typing import Any

import db_rows as rows
import httpx
import psycopg
import pytest
from fastapi import FastAPI
from fastmcp import Client
from gateway_harness import access_token, gateway
from mcp import MCPError
from mcp.types import TextResourceContents

from mcp_gateway.auth.scopes import Role

pytestmark = [pytest.mark.integration, pytest.mark.anyio]


def _document(db: psycopg.Connection, classification: str, *contents: str) -> str:
    """A Document's code, its chunks in order."""
    doc_id = rows.document(db, classification=classification)
    for index, content in enumerate(contents):
        rows.chunk(db, doc_id, classification, chunk_index=index, content=content)
    [(doc_code,)] = db.execute(
        "SELECT doc_code FROM kb.documents WHERE doc_id = %s", [doc_id]
    ).fetchall()
    return str(doc_code)


async def _read(app: FastAPI, role: Role, uri: str) -> dict[str, Any]:
    async with Client(gateway(httpx.ASGITransport(app=app), access_token(role))) as client:
        [content] = await client.read_resource(uri)
    assert isinstance(content, TextResourceContents)
    return json.loads(content.text)


async def _refused(app: FastAPI, role: Role, uri: str) -> str:
    async with Client(gateway(httpx.ASGITransport(app=app), access_token(role))) as client:
        with pytest.raises(MCPError) as caught:
            await client.read_resource(uri)
    return json.loads(caught.value.message)["error"]["code"]


async def test_a_customer_resource_is_masked_by_role_and_leaves_an_audit_record(
    core_api_app: FastAPI, committed: psycopg.Connection
) -> None:
    customer_id = rows.customer(committed, mobile="9876543210")
    rows.address(committed, customer_id)

    analyst = await _read(core_api_app, Role.ANALYST, f"customer://{customer_id}")
    officer = await _read(core_api_app, Role.COMPLIANCE_OFFICER, f"customer://{customer_id}")

    assert analyst["mobile"] == "******3210"
    assert officer["mobile"] == "9876543210"
    audited = committed.execute(
        "SELECT roles, outcome, pii_unmasked FROM ops.audit_log"
        " WHERE tool_name = 'resource:customer' AND %s = ANY(resource_ids) ORDER BY roles",
        [customer_id],
    ).fetchall()
    # Only the officer, who holds kyc:pii, was shown the mobile unmasked.
    assert audited == [(["analyst"], "success", False), (["compliance_officer"], "success", True)]


async def test_a_document_above_the_ceiling_is_neither_found_nor_read_as_a_resource(
    core_api_app: FastAPI, committed: psycopg.Connection
) -> None:
    doc_code = _document(committed, "confidential", "Escalate structuring alerts to the MLRO.")
    uri = f"kb://compliance/{doc_code}"

    analyst = await _read(core_api_app, Role.ANALYST, uri)
    support = await _refused(core_api_app, Role.SUPPORT_AGENT, uri)
    wrong_department = await _refused(core_api_app, Role.ANALYST, f"kb://engineering/{doc_code}")

    assert analyst["doc_code"] == doc_code
    assert analyst["chunks"][0]["content"].startswith("Escalate structuring")
    assert (support, wrong_department) == ("not_found", "not_found")


async def test_a_long_document_is_read_by_uri_to_its_last_chunk(
    core_api_app: FastAPI, committed: psycopg.Connection
) -> None:
    contents = [f"{i}. Escalate alerts. " + "Record the reason. " * 150 for i in range(6)]
    doc_code = _document(committed, "internal", *contents)

    read: list[str] = []
    uri = f"kb://compliance/{doc_code}"
    while True:
        window = await _read(core_api_app, Role.SUPPORT_AGENT, uri)
        read += [chunk["content"] for chunk in window["chunks"]]
        if window["next_chunk"] is None:
            break
        uri = f"kb://compliance/{doc_code}?from_chunk={window['next_chunk']}"

    assert read == contents
