"""Answer quality (RAG LLD §5). The server writes no answers; an eval-time model does, from
the passages search returned for each answerable golden question, and a judge scores it:

- **faithfulness**: the share of the answer's claims the passages support;
- **relevancy**: how directly it answers the question;
- **correctness**: how far it agrees with the golden question's reference answer.

The run is held to the mean faithfulness, because one judged answer is noisy and the gate is
about the retrieval feeding the model, not any single answer."""

from collections.abc import Awaitable, Callable, Iterable, Sequence
from dataclasses import dataclass
from statistics import fmean
from typing import Protocol

from kosha_evals.golden import GoldenQuestion


@dataclass(frozen=True)
class AnswerScore:
    faithfulness: float
    relevancy: float
    correctness: float


@dataclass(frozen=True)
class AnswerThresholds:
    faithfulness: float


ANSWER_GATES = AnswerThresholds(faithfulness=0.90)
"""RAG LLD §5's answer gate, held by the evaluation workflow against the real model."""

type Retrieve = Callable[[GoldenQuestion], Awaitable[Sequence[str]]]
type Write = Callable[[GoldenQuestion, Sequence[str]], Awaitable[str]]


class Judge(Protocol):
    async def judge(
        self, question: GoldenQuestion, answer: str, passages: Sequence[str]
    ) -> AnswerScore: ...


@dataclass(frozen=True)
class JudgedAnswer:
    id: str
    score: AnswerScore


@dataclass(frozen=True)
class AnswerScores:
    judged: tuple[JudgedAnswer, ...]

    @property
    def mean(self) -> AnswerScore:
        return AnswerScore(
            faithfulness=fmean(j.score.faithfulness for j in self.judged),
            relevancy=fmean(j.score.relevancy for j in self.judged),
            correctness=fmean(j.score.correctness for j in self.judged),
        )

    def failures(self, gates: AnswerThresholds) -> list[str]:
        mean = self.mean.faithfulness
        if mean < gates.faithfulness:
            return [f"faithfulness {mean:.3f} < {gates.faithfulness:.3f}"]
        return []


async def evaluate_answers(
    questions: Iterable[GoldenQuestion], retrieve: Retrieve, write: Write, judge: Judge
) -> AnswerScores:
    """Write and judge an answer for every answerable question, one at a time (the judge's
    rate limits, not speed, bound the run)."""
    judged: list[JudgedAnswer] = []
    for question in questions:
        if not question.expected:
            continue
        passages = await retrieve(question)
        answer = await write(question, passages)
        judged.append(JudgedAnswer(question.id, await judge.judge(question, answer, passages)))
    return AnswerScores(tuple(judged))


def render_answers(scores: AnswerScores, gates: AnswerThresholds, *, weakest: int = 15) -> str:
    mean = scores.mean
    worst = sorted(scores.judged, key=lambda j: j.score.faithfulness)[:weakest]
    lines = [
        "# Answer evaluation",
        "",
        f"{len(scores.judged)} answers written from the passages search returned, then judged.",
        "",
        "| Metric | Mean | Gate |",
        "|---|---|---|",
        f"| faithfulness | {mean.faithfulness:.3f} | ≥ {gates.faithfulness:.3f} |",
        f"| relevancy | {mean.relevancy:.3f} | |",
        f"| correctness | {mean.correctness:.3f} | |",
        "",
        f"## Least faithful ({len(worst)})",
        "",
        "| Question | Faithfulness | Relevancy | Correctness |",
        "|---|---|---|---|",
        *(
            f"| {j.id} | {j.score.faithfulness:.2f} | {j.score.relevancy:.2f} "
            f"| {j.score.correctness:.2f} |"
            for j in worst
        ),
    ]
    return "\n".join(lines) + "\n"
