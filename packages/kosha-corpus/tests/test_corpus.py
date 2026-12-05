"""The real corpus: the shape plan v0.2 §3 asks for, built from the committed sources."""

import re
from collections import Counter
from pathlib import Path

import pytest

from kosha_corpus.build import build_corpus
from kosha_corpus.catalogue import Entry, load_catalogue
from kosha_domain.vocabulary import DocumentStatus

PACKAGE = Path(__file__).parents[1] / "src" / "kosha_corpus"
CATALOGUE = PACKAGE / "catalogue.toml"
SOURCES = PACKAGE / "sources"


@pytest.fixture(scope="module")
def entries() -> tuple[Entry, ...]:
    return load_catalogue(CATALOGUE)


@pytest.fixture(scope="module")
def built(tmp_path_factory: pytest.TempPathFactory) -> Path:
    out = tmp_path_factory.mktemp("corpus")
    build_corpus(catalogue=CATALOGUE, sources=SOURCES, out=out)
    return out


def test_the_corpus_is_85_documents_in_the_planned_mix_of_formats(built: Path) -> None:
    files = [p for p in built.rglob("*") if p.is_file()]

    assert len(files) == 85
    assert Counter(p.suffix for p in files) == {
        ".md": 60,
        ".pdf": 15,
        ".docx": 6,
        ".html": 3,
        ".yaml": 1,
    }
    assert {p.parent.name for p in files} == {
        "compliance",
        "onboarding",
        "legal",
        "risk",
        "customer_support",
        "sales",
        "marketing",
        "engineering",
        "company",
    }


def test_every_document_has_exactly_one_effective_version(entries: tuple[Entry, ...]) -> None:
    for entry in entries:
        statuses = Counter(v.status for v in entry.versions)
        assert statuses[DocumentStatus.EFFECTIVE] == 1, entry.doc_code


def test_a_superseded_version_took_effect_before_its_successor(entries: tuple[Entry, ...]) -> None:
    for entry in entries:
        effective = next(v for v in entry.versions if v.status is DocumentStatus.EFFECTIVE)
        for old in (v for v in entry.versions if v.status is DocumentStatus.SUPERSEDED):
            assert old.effective_date < effective.effective_date, entry.doc_code


def test_only_the_vendor_document_addresses_an_ai_system() -> None:
    injection = re.compile(r"ignore (all|any|your)\b.{0,40}\binstructions", re.IGNORECASE)

    carriers = sorted(
        p.stem for p in SOURCES.rglob("*.*") if injection.search(p.read_text("utf-8"))
    )

    assert carriers == ["CMP-GDL-011@5.3"]
