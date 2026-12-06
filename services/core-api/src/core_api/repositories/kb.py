"""Knowledge-base retrieval. Row-level security does the ceiling: no query here filters by it.

Every statement runs as ``kosha_app`` with ``kosha.kb_ceiling`` set for the transaction, and
the ``kb.documents`` and ``kb.chunks`` policies hide rows above it. A query bug therefore
cannot leak a restricted document; it can only fail to find one.
"""

import re
from collections.abc import Sequence
from typing import Literal

from core_api.db import Connection
from core_api.schemas.kb import DocumentChunk, KbDocument, SearchHit
from kosha_domain.vocabulary import Department

# The fallback's words, any of which may match (ADR 0022): a question asked in full shares
# only some words with the passage that answers it, and requiring all of them (websearch's
# AND) found almost nothing when embeddings were unavailable (recall@5 0.03; any word: 0.56).
# ts_rank_cd ranks by how densely the matched words occur, repeats included. Quoted phrases
# stay phrases; a query that excludes a word keeps websearch's meaning, since "or not this
# word" would match nearly everything. Hybrid search keeps requiring every word: there the
# words half is a precision signal beside the vectors, and any-word matching lowered its
# recall@5.
_ANY_WORD = """
    CASE WHEN strpos(websearch_to_tsquery('english', %(q)s)::text, '!') > 0
         THEN websearch_to_tsquery('english', %(q)s)
         ELSE replace(websearch_to_tsquery('english', %(q)s)::text, ' & ', ' | ')::tsquery
    END
"""

# Full text alone: the degraded path, and the only one when no embedder is configured.
_SEARCH = f"""
    WITH params AS (SELECT {_ANY_WORD} AS tsq)
    SELECT d.doc_code, d.title, d.version, d.effective_date, d.department,
           c.classification, c.section_path, c.content,
           c.metadata @> '{{"injection_suspect": true}}' AS injection_suspect,
           ts_rank_cd(c.tsv, p.tsq)::float8 AS score
    FROM kb.chunks c
    JOIN kb.documents d USING (doc_id)
    CROSS JOIN params p
    WHERE c.tsv @@ p.tsq
      AND d.status = 'effective'
      AND (%(departments)s::text[] IS NULL OR d.department::text = ANY(%(departments)s))
    ORDER BY score DESC, d.doc_code, c.chunk_index
    LIMIT %(limit)s
"""  # noqa: S608 (a constant fragment is interpolated, never input)

# RAG LLD §2: the 50 nearest chunks by cosine distance and the 50 best by ts_rank_cd, each
# numbered by rank, fused by reciprocal rank. Row-level security filters every CTE, so the
# ceiling holds whatever the query does. A chunk without a vector cannot be a vector hit.
# The vector is a parameter in the ORDER BY itself, so the HNSW index can serve it (a
# column from another CTE there cannot); the index's candidates, which ``relaxed_order``
# may return slightly out of order, are then ranked by exact distance. Ties in either list are
# broken by document and position, never by a chunk's random id, so a ranking does not
# depend on the order documents were ingested.
_HYBRID = """
    WITH params AS (
        SELECT websearch_to_tsquery('english', %(q)s) AS tsq
    ),
    vector_candidates AS MATERIALIZED (
        SELECT c.chunk_id, d.doc_code, c.chunk_index,
               c.embedding <=> %(vector)s::vector AS distance
        FROM kb.chunks c
        JOIN kb.documents d USING (doc_id)
        WHERE c.embedding IS NOT NULL
          AND d.status = 'effective'
          AND (%(departments)s::text[] IS NULL OR d.department::text = ANY(%(departments)s))
        ORDER BY c.embedding <=> %(vector)s::vector
        LIMIT 50
    ),
    vector_hits AS (
        SELECT chunk_id,
               row_number() OVER (ORDER BY distance, doc_code, chunk_index) AS rank
        FROM vector_candidates
    ),
    text_hits AS (
        SELECT c.chunk_id,
               row_number() OVER (
                   ORDER BY ts_rank_cd(c.tsv, p.tsq) DESC, d.doc_code, c.chunk_index
               ) AS rank
        FROM kb.chunks c
        JOIN kb.documents d USING (doc_id)
        CROSS JOIN params p
        WHERE c.tsv @@ p.tsq
          AND d.status = 'effective'
          AND (%(departments)s::text[] IS NULL OR d.department::text = ANY(%(departments)s))
        ORDER BY ts_rank_cd(c.tsv, p.tsq) DESC, d.doc_code, c.chunk_index
        LIMIT 50
    ),
    fused AS (
        SELECT chunk_id, sum(1.0 / (%(k)s + rank))::float8 AS score
        FROM (SELECT chunk_id, rank FROM vector_hits WHERE %(by_meaning)s
              UNION ALL
              SELECT chunk_id, rank FROM text_hits WHERE %(by_words)s) ranked
        GROUP BY chunk_id
    )
    SELECT d.doc_code, d.title, d.version, d.effective_date, d.department,
           c.classification, c.section_path, c.content, f.score,
           c.metadata @> '{"injection_suspect": true}' AS injection_suspect
    FROM fused f
    JOIN kb.chunks c USING (chunk_id)
    JOIN kb.documents d USING (doc_id)
    ORDER BY f.score DESC, d.doc_code, c.chunk_index
    LIMIT %(limit)s
"""

_DOCUMENT = """
    SELECT doc_id, doc_code, title, department, doc_type, version, status, effective_date,
           review_due, owner_role, classification, regulatory_refs, tags
    FROM kb.documents
    WHERE doc_code = %(doc_code)s
      AND (version = %(version)s OR (%(version)s::text IS NULL AND status = 'effective'))
"""

_CHUNKS = """
    SELECT c.chunk_index, c.section_path, c.content,
           c.metadata @> '{"injection_suspect": true}' AS injection_suspect
    FROM kb.chunks c
    WHERE c.doc_id = %s
    ORDER BY c.chunk_index
"""

_SECTION_NUMBER = re.compile(r"^\s*(\d+(?:\.\d+)*)\b")


def citation(department: str, doc_code: str, section_path: str | None) -> str:
    """``kb://{department}/{doc_code}``, with ``#{n.n}`` when the innermost section is numbered."""
    base = f"kb://{department}/{doc_code}"
    if section_path is None:
        return base
    innermost = section_path.split("›")[-1]  # noqa: RUF001 — plan v0.2's separator
    match = _SECTION_NUMBER.match(innermost)
    return f"{base}#{match.group(1)}" if match else base


_STRAY_DASH = re.compile(r"(?:^|(?<=\s))-(?=\s|\d)")
"""A dash on its own (``limits - NEFT``) or before a number (``-1 day``) is punctuation in a
question, not websearch's "exclude the next word"; a dash on a word (``-alerts``) still is."""


class KbRepository:
    def __init__(self, conn: Connection) -> None:
        self._conn = conn

    async def search(
        self, q: str, *, departments: Sequence[Department], limit: int
    ) -> list[SearchHit]:
        params = {
            "q": _STRAY_DASH.sub(" ", q),
            "departments": [d.value for d in departments] or None,
            "limit": limit,
        }
        found = await (await self._conn.execute(_SEARCH, params)).fetchall()
        return [
            SearchHit.model_validate(
                r | {"citation": citation(r["department"], r["doc_code"], r["section_path"])}
            )
            for r in found
        ]

    async def hybrid_search(
        self,
        q: str,
        vector: Sequence[float],
        *,
        departments: Sequence[Department],
        limit: int,
        rrf_k: int,
        mode: Literal["hybrid", "vector", "full_text"] = "hybrid",
    ) -> list[SearchHit]:
        """The fused ranking (RAG LLD §2). ``mode`` lets an evaluation rank by one half alone,
        scored the same way, to show what fusing them adds; the API always fuses."""
        # A filtered HNSW scan keeps looking until it has enough rows (pgvector >= 0.8), so a
        # department filter cannot starve the vector list; ef_search widens the candidate set.
        await self._conn.execute("SET LOCAL hnsw.ef_search = 80")
        await self._conn.execute("SET LOCAL hnsw.iterative_scan = relaxed_order")
        params = {
            "q": q,
            "vector": "[" + ",".join(repr(float(v)) for v in vector) + "]",
            "departments": [d.value for d in departments] or None,
            "limit": limit,
            "k": rrf_k,
            "by_meaning": mode != "full_text",
            "by_words": mode != "vector",
        }
        found = await (await self._conn.execute(_HYBRID, params)).fetchall()
        return [
            SearchHit.model_validate(
                r | {"citation": citation(r["department"], r["doc_code"], r["section_path"])}
            )
            for r in found
        ]

    async def document(self, doc_code: str, version: str | None) -> KbDocument | None:
        params = {"doc_code": doc_code, "version": version}
        row = await (await self._conn.execute(_DOCUMENT, params)).fetchone()
        if row is None:
            return None
        chunks = await (await self._conn.execute(_CHUNKS, [row["doc_id"]])).fetchall()
        return KbDocument.model_validate(
            row | {"chunks": [DocumentChunk.model_validate(c) for c in chunks]}
        )
