"""Retrieval metrics for one golden question (RAG LLD §5).

A ranked passage answers an expected section when it is in the same Document and is that
section or one inside it: a chunk of 4.2.1 answers 4.2, but a chunk of 4.2 does not answer
4.2.1 (the question needs the narrower text), and 4.20 is not inside 4.2. Each expected
section is credited once, at the first passage that answers it, so a Document split into many
chunks of one section cannot score more than a ranking that found every section.
"""

import math
from collections.abc import Sequence
from dataclasses import dataclass


@dataclass(frozen=True)
class Section:
    doc_code: str
    number: str | None
    """The section's number, as in a citation's fragment (``4.2.1``); ``None`` for an
    unnumbered passage such as a revision history."""


def _answers(found: Section, expected: Section) -> bool:
    return (
        found.doc_code == expected.doc_code
        and found.number is not None
        and expected.number is not None
        and (found.number == expected.number or found.number.startswith(f"{expected.number}."))
    )


def _credits(ranked: Sequence[Section], expected: Sequence[Section]) -> list[bool]:
    """For each ranked passage, whether it is the first to answer some expected section."""
    credited: set[Section] = set()
    gains: list[bool] = []
    for found in ranked:
        fresh = [e for e in expected if e not in credited and _answers(found, e)]
        credited.update(fresh)
        gains.append(bool(fresh))
    return gains


def recall_at(k: int, ranked: Sequence[Section], expected: Sequence[Section]) -> float:
    """The share of expected sections answered within the top ``k``."""
    if not expected:
        return 1.0
    answered = {e for e in expected for found in ranked[:k] if _answers(found, e)}
    return len(answered) / len(set(expected))


def reciprocal_rank(ranked: Sequence[Section], expected: Sequence[Section]) -> float:
    """``1 / rank`` of the first passage answering any expected section; 0 if none does."""
    for rank, found in enumerate(ranked, start=1):
        if any(_answers(found, e) for e in expected):
            return 1 / rank
    return 0.0


def ndcg_at(k: int, ranked: Sequence[Section], expected: Sequence[Section]) -> float:
    """Normalised discounted cumulative gain over the top ``k``, a gain of 1 for each passage
    that is the first to answer an expected section."""
    if not expected:
        return 1.0
    dcg = sum(
        1 / math.log2(rank + 1)
        for rank, gain in enumerate(_credits(ranked[:k], expected), start=1)
        if gain
    )
    ideal = sum(1 / math.log2(rank + 1) for rank in range(1, min(len(set(expected)), k) + 1))
    return dcg / ideal
