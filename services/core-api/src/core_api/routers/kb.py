"""`/v1/kb`: search the knowledge base and read one document, within the caller's ceiling."""

import logging
import re
from typing import Annotated, Any

from fastapi import APIRouter, Query, Request

from core_api.budget import request_deadline
from core_api.deps import CallerDep, DatabaseDep, require
from core_api.embeddings import QueryEmbedder
from core_api.errors import InvalidArgumentError, NotFoundError
from core_api.repositories.kb import KbRepository
from core_api.schemas.kb import KbDocument, SearchResults
from kosha_domain.vocabulary import Department
from kosha_embeddings import EmbeddingsUnavailable
from kosha_resilience import Deadline

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/v1/kb", tags=["knowledge base"])

_DOC_CODE = re.compile(r"^[A-Z]{2,4}-[A-Z]{2,5}-[0-9]{3}$")

_ERRORS: dict[int | str, dict[str, Any]] = {
    400: {"description": "Invalid argument"},
    503: {"description": "Database unavailable; retry shortly"},
    504: {"description": "Deadline exceeded"},
}


_EMBED_FLOOR_S = 0.2
"""Less than this left for the embedding is not worth a call."""


def _embedding_budget(deadline: Deadline | None, reserve_s: float) -> tuple[bool, Deadline | None]:
    """Whether to embed the query, and by when: the request's deadline less ``reserve_s`` for
    the search itself; not at all when that leaves too little; with no deadline of its own
    when the request carries none (the embedder's attempt cap bounds it then)."""
    if deadline is None:
        return True, None
    embed_by = Deadline(at=deadline.at - reserve_s, clock=deadline.clock)
    return embed_by.remaining() >= _EMBED_FLOOR_S, embed_by


@router.get("/search", summary="Search the knowledge base", responses=_ERRORS)
async def search_knowledge_base(
    *,
    request: Request,
    caller: CallerDep,
    database: DatabaseDep,
    q: Annotated[
        str,
        Query(
            min_length=2,
            max_length=400,
            description="A question in full, or words or a quoted phrase.",
        ),
    ],
    department: Annotated[list[Department] | None, Query()] = None,
    limit: Annotated[int, Query(ge=1, le=20)] = 8,
) -> SearchResults:
    """Passages from effective documents, best first; nothing above the caller's ceiling.

    Hybrid when a query vector can be had (full-text and vector candidates fused by
    reciprocal rank); full text, marked degraded, when the embedder is configured but
    unavailable; full text when none is configured."""
    embedder: QueryEmbedder | None = request.app.state.query_embedder
    settings = request.app.state.settings
    vector: list[float] | None = None
    degraded = False
    if embedder is not None:
        worth_trying, budget = _embedding_budget(
            request_deadline.get(), settings.embedding_search_reserve_s
        )
        if not worth_trying:
            logger.info("search by words: the budget leaves no time to embed the query")
            degraded = True
        else:
            try:
                [vector] = await embedder.embed([q], deadline=budget)
            except EmbeddingsUnavailable as exc:
                logger.warning("search falls back to full text: %s", exc)
                degraded = True
            except Exception:  # embeddings never fail a search; they only make it better
                logger.exception("the query embedder failed unexpectedly")
                degraded = True
    departments = department or ()
    async with require(database).unit_of_work(caller, read_only=True) as conn:
        repository = KbRepository(conn)
        if vector is None:
            hits = await repository.search(q, departments=departments, limit=limit)
        else:
            hits = await repository.hybrid_search(
                q, vector, departments=departments, limit=limit, rrf_k=settings.rrf_k
            )
    return SearchResults(
        retrieval="full_text" if vector is None else "hybrid",
        degraded=degraded,
        degraded_reason="embeddings_unavailable" if degraded else None,
        results=hits,
    )


@router.get(
    "/documents/{doc_code}",
    summary="Get a knowledge-base document",
    responses={**_ERRORS, 404: {"description": "No such document within the caller's ceiling"}},
)
async def get_document(
    doc_code: str,
    caller: CallerDep,
    database: DatabaseDep,
    version: Annotated[
        str | None,
        Query(pattern=r"^[0-9]+(\.[0-9]+)*$", description="Defaults to the effective version."),
    ] = None,
) -> KbDocument:
    """The document with its chunks in order. Above the ceiling it reads as missing."""
    if not _DOC_CODE.match(doc_code):
        msg = f"{doc_code!r} is not a document code such as CMP-SOP-004"
        raise InvalidArgumentError(msg)
    async with require(database).unit_of_work(caller, read_only=True) as conn:
        document = await KbRepository(conn).document(doc_code, version)
    if document is None:
        # The same answer whether the document is missing or above the ceiling, so a
        # caller cannot probe for documents they may not read.
        msg = f"document {doc_code} not found"
        raise NotFoundError(msg)
    return document
