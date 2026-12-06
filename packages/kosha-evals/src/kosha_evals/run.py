"""A retrieval run: each golden question asked of a search, its ranking scored, the scores
averaged overall and per kind of question, and held to thresholds (RAG LLD §5).

Out-of-scope questions have no section to find, so they are not scored. A search that
degraded to full text is a failed run, whatever its scores: the numbers would not be the
hybrid retrieval's.
"""

from collections import defaultdict
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass, field
from statistics import fmean

from kosha_evals.golden import GoldenQuestion, Kind
from kosha_evals.metrics import Section, ndcg_at, recall_at, reciprocal_rank


@dataclass(frozen=True)
class Ranking:
    """What a search returned for one question, best first."""

    sections: tuple[Section, ...]
    degraded: bool = False
    passages: tuple[str, ...] = ()
    """The passages' text, best first, for an answer to be written from."""


@dataclass(frozen=True)
class Thresholds:
    recall_at_5: float
    mrr: float


GATES = Thresholds(recall_at_5=0.85, mrr=0.70)
"""RAG LLD §5's retrieval gates, held by CI on the recorded vectors."""


@dataclass(frozen=True)
class Metrics:
    recall_at_5: float
    recall_at_10: float
    mrr: float
    ndcg_at_10: float

    @classmethod
    def mean(cls, scored: Sequence["Scored"]) -> "Metrics":
        return cls(
            recall_at_5=fmean(s.recall_at_5 for s in scored),
            recall_at_10=fmean(s.recall_at_10 for s in scored),
            mrr=fmean(s.reciprocal_rank for s in scored),
            ndcg_at_10=fmean(s.ndcg_at_10 for s in scored),
        )


@dataclass(frozen=True)
class Scored:
    id: str
    kind: Kind
    expected: tuple[Section, ...]
    recall_at_5: float
    recall_at_10: float
    reciprocal_rank: float
    ndcg_at_10: float
    degraded: bool

    @classmethod
    def of(cls, question: GoldenQuestion, ranking: Ranking) -> "Scored":
        found, expected = ranking.sections, question.expected
        return cls(
            id=question.id,
            kind=question.kind,
            expected=expected,
            recall_at_5=recall_at(5, found, expected),
            recall_at_10=recall_at(10, found, expected),
            reciprocal_rank=reciprocal_rank(found[:10], expected),
            ndcg_at_10=ndcg_at(10, found, expected),
            degraded=ranking.degraded,
        )


@dataclass(frozen=True)
class Scores:
    scored: tuple[Scored, ...]
    overall: Metrics
    by_kind: dict[Kind, Metrics] = field(default_factory=dict[Kind, Metrics])

    @property
    def questions(self) -> int:
        return len(self.scored)

    @property
    def misses_at_5(self) -> list[Scored]:
        """Questions with an expected section not found in the top five."""
        return [s for s in self.scored if s.recall_at_5 < 1.0]

    @property
    def degraded(self) -> int:
        return sum(s.degraded for s in self.scored)

    def failures(self, thresholds: Thresholds) -> list[str]:
        """Why this run fails ``thresholds``; empty when it passes."""
        failed: list[str] = []
        if self.overall.recall_at_5 < thresholds.recall_at_5:
            failed.append(f"recall@5 {self.overall.recall_at_5:.3f} < {thresholds.recall_at_5:.3f}")
        if self.overall.mrr < thresholds.mrr:
            failed.append(f"MRR {self.overall.mrr:.3f} < {thresholds.mrr:.3f}")
        if self.degraded:
            failed.append(
                f"{self.degraded} search{'es' if self.degraded > 1 else ''} degraded to full text"
            )
        return failed


def evaluate(
    questions: Iterable[GoldenQuestion], search: Callable[[GoldenQuestion], Ranking]
) -> Scores:
    """Ask ``search`` every answerable question and score its ranking."""
    scored = tuple(Scored.of(q, search(q)) for q in questions if q.expected)
    kinds: defaultdict[Kind, list[Scored]] = defaultdict(list)
    for item in scored:
        kinds[item.kind].append(item)
    return Scores(
        scored=scored,
        overall=Metrics.mean(scored),
        by_kind={kind: Metrics.mean(items) for kind, items in sorted(kinds.items())},
    )
