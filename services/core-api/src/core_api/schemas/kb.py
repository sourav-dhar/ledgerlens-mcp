"""Knowledge-base results and documents as the API returns them."""

from datetime import date
from typing import Literal

from pydantic import BaseModel

from kosha_domain.vocabulary import Classification, Department, DocumentStatus, DocumentType


class SearchHit(BaseModel):
    doc_code: str
    title: str
    version: str
    effective_date: date
    department: Department
    classification: Classification
    section_path: str | None
    content: str
    injection_suspect: bool = False
    """The ingestion scanner found text written to steer an AI that reads it (RAG LLD §4).
    The passage is returned as it is; whoever passes it to a model should treat it as data."""
    score: float
    """Hybrid: the reciprocal-rank score. Full text: ``ts_rank_cd``."""
    citation: str
    """``kb://{department}/{doc_code}#{section}``, the form the gateway's resources use."""


class SearchResults(BaseModel):
    retrieval: Literal["full_text", "hybrid"]
    """``hybrid`` fuses full-text and vector candidates by reciprocal rank (RAG LLD §2);
    ``full_text`` when no query vector could be had, or no embedder is configured."""
    degraded: bool = False
    """True when hybrid search was meant but the query could not be embedded (resilience
    LLD §8): the results are full-text only."""
    degraded_reason: Literal["embeddings_unavailable"] | None = None
    results: list[SearchHit]
    """Best first. Only effective versions, and only up to the caller's ceiling."""


class DocumentChunk(BaseModel):
    chunk_index: int
    section_path: str | None
    content: str
    injection_suspect: bool = False
    """The ingestion scanner found text written to steer an AI that reads it (RAG LLD §4).
    The passage is returned as it is; whoever passes it to a model should treat it as data."""


class KbDocument(BaseModel):
    doc_code: str
    title: str
    department: Department
    doc_type: DocumentType
    version: str
    status: DocumentStatus
    effective_date: date
    review_due: date | None
    owner_role: str | None
    classification: Classification
    regulatory_refs: list[str]
    tags: list[str]
    chunks: list[DocumentChunk]
    """In document order."""
