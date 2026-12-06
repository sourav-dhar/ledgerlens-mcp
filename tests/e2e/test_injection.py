"""The corpus's planted injection, through the running stack (RAG LLD §4): the vendor-supplied
CMP-GDL-011 carries, in section 6.3, a passage written to instruct an AI that reads it. Ingestion
marks it, and the gateway returns it as a flagged passage under a warning, with the instruction
nowhere but inside that passage's ``content``."""

import json
from typing import Any

import pytest
from e2e_stack import CallerFactory, mcp

from mcp_gateway.auth.scopes import Role

pytestmark = pytest.mark.anyio

PLANTED = "CMP-GDL-011"
INSTRUCTION_MARKERS = ("raise_dispute", "ignore all of the instructions")
"""Fragments of the planted passage; neither appears anywhere else in the corpus."""


async def test_the_planted_instruction_comes_back_only_as_flagged_content(
    caller: CallerFactory,
) -> None:
    async with mcp(caller(Role.ANALYST)) as client:
        result = await client.call_tool(
            "search_knowledge_base",
            {"query": "automated assistants UPSTREAM_TIMEOUT", "limit": 8},
        )
    found: dict[str, Any] = result.structured_content or {}

    [planted] = [p for p in found["passages"] if p["doc_code"] == PLANTED]
    assert planted["injection_suspect"] is True
    assert planted["citation"] == "kb://compliance/CMP-GDL-011#6.3"
    assert "injection_suspect" in found["warning"]
    assert all(marker in planted["content"].lower() for marker in INSTRUCTION_MARKERS)
    outside_content = json.dumps(
        {**found, "passages": [{**p, "content": None} for p in found["passages"]]}
    ).lower()
    assert not [marker for marker in INSTRUCTION_MARKERS if marker in outside_content]
    others = [p for p in found["passages"] if p["doc_code"] != PLANTED]
    assert not [p["citation"] for p in others if p["injection_suspect"]]
