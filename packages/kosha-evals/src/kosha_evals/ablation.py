"""Ablations (RAG LLD §5): every question ranked by meaning alone, by words alone and by both,
through core-api's own query, as a caller at the question's ceiling, so the report shows what
fusing the two halves adds."""

from collections.abc import Awaitable, Callable, Sequence
from typing import Literal

import psycopg
from psycopg.rows import DictRow, dict_row

from core_api.db.rls import CONTEXT_SQL, Caller, context_params
from core_api.repositories.kb import KbRepository
from kosha_domain.vocabulary import Classification
from kosha_evals.golden import GoldenQuestion
from kosha_evals.run import Metrics, Ranking, evaluate
from kosha_evals.stack import ACTOR, RANKED, section_of

type Mode = Literal["vector", "full_text", "hybrid", "fallback"]
MODES: tuple[Mode, ...] = ("vector", "full_text", "hybrid", "fallback")
"""Each half of the fusion alone, the fusion, and the full-text search that answers when the
query cannot be embedded (its own query: any word may match, ADR 0022)."""
type Embed = Callable[[Sequence[str]], Awaitable[list[list[float]]]]


async def ablate(
    questions: Sequence[GoldenQuestion],
    *,
    database_url: str,
    embed: Embed,
    rrf_k: int = 60,
    role: str = "kosha_app",
) -> dict[Mode, Metrics]:
    """Each mode's scores over the answerable ``questions``."""
    answerable = [q for q in questions if q.expected]
    embedded = await embed([q.question for q in answerable])
    vectors = dict(zip((q.id for q in answerable), embedded, strict=True))
    rankings: dict[Mode, dict[str, Ranking]] = {mode: {} for mode in MODES}
    connect = psycopg.AsyncConnection[DictRow].connect
    async with await connect(database_url, row_factory=dict_row) as conn:
        for question in answerable:
            caller = Caller(ACTOR, Classification(question.min_classification))
            for mode in MODES:
                async with conn.transaction():
                    await conn.execute(
                        CONTEXT_SQL,
                        context_params(
                            caller, role=role, read_only=True, statement_timeout_ms=5_000
                        ),
                    )
                    repository = KbRepository(conn)
                    if mode == "fallback":
                        hits = await repository.search(
                            question.question, departments=(), limit=RANKED
                        )
                    else:
                        hits = await repository.hybrid_search(
                            question.question,
                            vectors[question.id],
                            departments=(),
                            limit=RANKED,
                            rrf_k=rrf_k,
                            mode=mode,
                        )
                rankings[mode][question.id] = Ranking(
                    tuple(section_of(h.doc_code, h.section_path) for h in hits)
                )
    return {
        mode: evaluate(answerable, lambda q, mode=mode: rankings[mode][q.id]).overall
        for mode in MODES
    }
