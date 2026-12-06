"""The golden set can be scored: every expected section exists in an effective document a
caller at the question's ceiling can read, read the way a search result names its section."""

from pathlib import Path

import pytest

from ingest_worker.prepare import prepare
from kosha_domain.vocabulary import DocumentStatus
from kosha_evals.golden import load
from kosha_evals.metrics import Section
from kosha_evals.stack import section_of

CORPUS = Path(__file__).parents[3] / "corpus"
LEVELS = ("public", "internal", "confidential", "restricted")


def test_every_expected_section_is_answered_by_a_chunk_its_asker_can_read() -> None:
    readable: dict[Section, str] = {}
    for path in sorted(p for p in CORPUS.rglob("*") if p.is_file()):
        prepared = prepare(path.read_bytes(), path.name)
        if prepared.document.status is not DocumentStatus.EFFECTIVE:
            continue
        for chunk in prepared.chunks:
            found = section_of(prepared.document.doc_code, chunk.section_path)
            readable.setdefault(found, prepared.document.classification.value)

    unanswerable = [
        (q.id, expected)
        for q in load()
        for expected in q.expected
        if not any(
            found.doc_code == expected.doc_code
            and found.number is not None
            and (found.number == expected.number or found.number.startswith(f"{expected.number}."))
            and LEVELS.index(level) <= LEVELS.index(q.min_classification)
            for found, level in readable.items()
        )
    ]

    assert unanswerable == []


def test_a_section_written_as_a_number_is_refused(tmp_path: Path) -> None:
    (tmp_path / "x.yaml").write_text(
        "- id: x-1\n  question: Why?\n  kind: fact\n"
        "  expected: [{doc_code: CMP-SOP-001, section: 4.10}]\n"
        "  answer: Because.\n  min_classification: public\n",
        "utf-8",
    )

    with pytest.raises(ValueError, match="quoted"):
        load(tmp_path)
