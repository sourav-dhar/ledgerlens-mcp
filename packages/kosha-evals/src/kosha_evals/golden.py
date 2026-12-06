"""The golden questions (RAG LLD §5), written per department in ``kosha-corpus/golden``: each
with the sections that answer it, a reference answer, and the lowest ceiling that can read
every one of those sections."""

from pathlib import Path
from typing import Literal, cast

import yaml
from pydantic import BaseModel, ConfigDict, field_validator

from kosha_evals.metrics import Section

GOLDEN = Path(__file__).parents[3] / "kosha-corpus" / "golden"

type Kind = Literal[
    "fact", "table_lookup", "cross_reference", "version_trap", "edge_case", "out_of_scope"
]
type Ceiling = Literal["public", "internal", "confidential", "restricted"]


class GoldenQuestion(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    id: str
    question: str
    kind: Kind
    expected: tuple[Section, ...]
    """Empty for an out-of-scope question: nothing in the corpus answers it."""
    answer: str
    min_classification: Ceiling

    @field_validator("expected", mode="before")
    @classmethod
    def _sections(cls, value: object) -> object:
        if isinstance(value, list):
            items = cast("list[dict[str, object]]", value)
            for item in items:
                if not isinstance(item.get("section"), str):
                    # YAML reads 4.10 as the number 4.1: sections must be quoted.
                    msg = f"section {item.get('section')!r} must be a quoted string"
                    raise ValueError(msg)  # noqa: TRY004 (pydantic reports ValueError)
            return tuple(Section(str(i["doc_code"]), str(i["section"])) for i in items)
        return value


def load(folder: Path = GOLDEN) -> tuple[GoldenQuestion, ...]:
    """Every question in ``folder``'s YAML files, in file then file order."""
    questions: list[GoldenQuestion] = []
    for path in sorted(folder.glob("*.yaml")):
        items = cast("list[object]", yaml.safe_load(path.read_text("utf-8")) or [])
        for item in items:
            try:
                questions.append(GoldenQuestion.model_validate(item))
            except ValueError as exc:
                msg = f"{path.name}: {exc}"
                raise ValueError(msg) from exc
    return tuple(questions)
