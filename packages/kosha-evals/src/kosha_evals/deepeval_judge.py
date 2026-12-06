"""The answer judge, DeepEval's metrics on the evaluation model (RAG LLD §5).

DeepEval is installed only by the evaluation workflow (`uv sync --group answers`), so this
module is left out of the type check and coverage, which run without it; `answers.Judge` is the
typed seam, and the workflow's run is this module's test. Its telemetry is switched off there
(``DEEPEVAL_TELEMETRY_OPT_OUT``)."""

from collections.abc import Sequence

from deepeval.metrics import AnswerRelevancyMetric, FaithfulnessMetric, GEval
from deepeval.models import OpenAIModel
from deepeval.test_case import LLMTestCase, SingleTurnParams

from kosha_evals.answers import AnswerScore
from kosha_evals.golden import GoldenQuestion

_CORRECTNESS = (
    "Judge whether the actual output agrees with the expected output on every fact a staff "
    "member would act on: amounts, limits, deadlines, dates, who decides, and what must or must "
    "not be done. Extra correct detail is fine; a contradiction or a missing key fact is not. "
    "An expected output that says the question cannot be answered is matched only by an "
    "actual output that also declines."
)


class DeepEvalJudge:
    def __init__(self, model: str, api_key: str) -> None:
        judge = OpenAIModel(model=model, api_key=api_key)
        self._faithfulness = FaithfulnessMetric(model=judge, async_mode=True)
        self._relevancy = AnswerRelevancyMetric(model=judge, async_mode=True)
        self._correctness = GEval(
            name="Correctness",
            criteria=_CORRECTNESS,
            evaluation_params=[
                SingleTurnParams.INPUT,
                SingleTurnParams.ACTUAL_OUTPUT,
                SingleTurnParams.EXPECTED_OUTPUT,
            ],
            model=judge,
            async_mode=True,
        )

    async def judge(
        self, question: GoldenQuestion, answer: str, passages: Sequence[str]
    ) -> AnswerScore:
        case = LLMTestCase(
            input=question.question,
            actual_output=answer,
            expected_output=question.answer,
            retrieval_context=list(passages),
        )
        return AnswerScore(
            faithfulness=await self._faithfulness.a_measure(case, _show_indicator=False),
            relevancy=await self._relevancy.a_measure(case, _show_indicator=False),
            correctness=await self._correctness.a_measure(case, _show_indicator=False),
        )
