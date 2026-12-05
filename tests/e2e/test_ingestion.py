"""A document put in the corpus bucket reaches the gateway's search: S3 notifies the ingest
queue, the worker container ingests it, and core-api serves it."""

import uuid

import anyio
import boto3
import pytest
from corpus_files import corpus_file
from e2e_stack import DYNAMODB, CallerFactory, mcp

from mcp_gateway.auth.scopes import Role

pytestmark = pytest.mark.anyio

BUCKET = "kosha-corpus"


async def _found(caller: CallerFactory, word: str) -> list[str]:
    async with mcp(caller(Role.ANALYST)) as client:
        result = await client.call_tool("search_knowledge_base", {"query": word})
    assert result.structured_content is not None
    return [p["doc_code"] for p in result.structured_content["passages"]]


async def test_an_uploaded_document_is_searchable_once_the_worker_ingests_it(
    caller: CallerFactory,
) -> None:
    # A word no earlier run used, so finding it proves this run's upload was ingested.
    word = f"tx{uuid.uuid4().hex[:10]}"
    s3 = boto3.client(  # pyright: ignore[reportUnknownMemberType]
        "s3",
        endpoint_url=DYNAMODB,
        region_name="eu-north-1",
        aws_access_key_id="test",
        aws_secret_access_key="test",  # noqa: S106 (LocalStack accepts any credentials)
    )

    s3.put_object(
        Bucket=BUCKET, Key="compliance/CMP-SOP-989@1.0.md", Body=corpus_file("CMP-SOP-989", word)
    )

    # Hybrid search also returns the nearest passages by meaning, so the new document must
    # rank first for its word rather than be the only hit.
    found: list[str] = []
    for _ in range(60):  # the worker long-polls, so this is usually found within a second
        if (found := await _found(caller, word))[:1] == ["CMP-SOP-989"]:
            break
        await anyio.sleep(1)
    assert found[:1] == ["CMP-SOP-989"]
