"""Hybrid search on the running stack: core-api embeds the query through the embeddings
simulator, which replays the vectors recorded from OpenAI, and degrades to full text when the
simulator is made to throttle (its chaos knobs, bound to loopback)."""

import os
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import httpx
import pytest
import yaml
from e2e_stack import CallerFactory, mcp

from mcp_gateway.auth.scopes import Role

pytestmark = pytest.mark.anyio

EMBEDDINGS = os.environ.get("E2E_EMBEDDINGS_URL", "http://127.0.0.1:8703")
GOLDEN = Path(__file__).parents[2] / "packages" / "kosha-corpus" / "golden"


async def _search(caller: CallerFactory, query: str) -> dict[str, Any]:
    async with mcp(caller(Role.ANALYST)) as client:
        result = await client.call_tool("search_knowledge_base", {"query": query})
    assert result.structured_content is not None
    return result.structured_content


@pytest.fixture
def throttled() -> Iterator[None]:
    with httpx.Client(base_url=EMBEDDINGS) as sim:
        sim.put("/admin/chaos", json={"throttle": True}).raise_for_status()
        try:
            yield
        finally:
            sim.delete("/admin/chaos").raise_for_status()


def _golden(question_id: str) -> str:
    """A golden question's text: its vector was recorded from OpenAI, so the simulator answers
    with the real one (an unrecorded text gets a stand-in that means nothing)."""
    for item in yaml.safe_load((GOLDEN / "compliance.yaml").read_text("utf-8")):
        if item["id"] == question_id:
            return str(item["question"])
    raise LookupError(question_id)


async def test_a_search_ranks_by_meaning_and_words_together(caller: CallerFactory) -> None:
    # cmp-06: "For someone onboarded remotely without Aadhaar OTP e-KYC, what has to be true of
    # their first transaction?", answered by CMP-SOP-004 section 4.2.1.
    found = await _search(caller, _golden("cmp-06"))

    assert (found["retrieval"], found["degraded"]) == ("hybrid", False)
    assert "kb://compliance/CMP-SOP-004#4.2.1" in [p["citation"] for p in found["passages"]]


async def test_without_embeddings_a_search_falls_back_to_words_and_says_so(
    caller: CallerFactory, throttled: None
) -> None:
    del throttled
    found = await _search(caller, "foreign politically exposed person source of wealth")

    assert (found["retrieval"], found["degraded"], found["degraded_reason"]) == (
        "full_text",
        True,
        "embeddings_unavailable",
    )
    assert found["passages"]  # words alone still find it
