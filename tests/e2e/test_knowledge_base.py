"""The corpus, loaded through ingestion (`poe corpus-load`), is what the knowledge tools serve."""

import pytest
from e2e_stack import CallerFactory, mcp

from mcp_gateway.auth.scopes import Role

pytestmark = pytest.mark.anyio


async def test_the_loaded_corpus_is_searchable_through_the_gateway(caller: CallerFactory) -> None:
    async with mcp(caller(Role.ANALYST)) as client:
        result = await client.call_tool(
            "search_knowledge_base",
            {"query": "foreign politically exposed person source of wealth"},
        )

    assert result.structured_content is not None
    citations = [p["citation"] for p in result.structured_content["passages"]]
    assert "kb://compliance/CMP-SOP-004#4.2.2" in citations


async def test_a_document_reads_back_in_its_effective_version(caller: CallerFactory) -> None:
    async with mcp(caller(Role.ANALYST)) as client:
        result = await client.call_tool("get_document", {"doc_code": "ONB-SOP-004"})

    assert result.structured_content is not None
    document = result.structured_content
    assert (document["doc_code"], document["version"]) == ("ONB-SOP-004", "2.0")
