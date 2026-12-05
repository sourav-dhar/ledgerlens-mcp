"""Every committed corpus file reads back to what its Markdown rendering says.

The Markdown rendering is the reference because nothing is lost writing or reading it; a PDF,
DOCX or HTML rendering of the same source must give the same document record, the same
sections and the same words.
"""

from dataclasses import replace
from pathlib import Path

import pytest

from ingest_worker.prepare import PreparedDocument, prepare
from kosha_corpus import render
from kosha_corpus.build import SUFFIX
from kosha_corpus.catalogue import Entry, Version, load_catalogue
from kosha_corpus.sources import read_source
from kosha_domain.vocabulary import SourceFormat

ROOT = Path(__file__).parents[3]
PACKAGE = ROOT / "packages" / "kosha-corpus" / "src" / "kosha_corpus"
CORPUS = ROOT / "corpus"

RENDERED = [
    pytest.param(entry, version, id=f"{entry.doc_code}@{version.version}")
    for entry in load_catalogue(PACKAGE / "catalogue.toml")
    if entry.source_format in (SourceFormat.PDF, SourceFormat.DOCX, SourceFormat.HTML)
    for version in entry.versions
]


def _words(prepared: PreparedDocument) -> list[tuple[str | None, str]]:
    return [(c.section_path, " ".join(c.content.split())) for c in prepared.chunks]


@pytest.mark.parametrize(("entry", "version"), RENDERED)
def test_a_rendered_document_reads_back_like_its_markdown(entry: Entry, version: Version) -> None:
    name = f"{entry.doc_code}@{version.version}"
    source = read_source(PACKAGE / "sources" / entry.department / f"{name}.md")
    reference = prepare(render.markdown(entry, version, source).encode(), f"{name}.md")
    filename = f"{name}.{SUFFIX[entry.source_format]}"

    prepared = prepare((CORPUS / entry.department / filename).read_bytes(), filename)

    assert replace(prepared.document, source_format=SourceFormat.MD) == reference.document
    assert _words(prepared) == _words(reference)
