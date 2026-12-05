"""`prepare` reads a rendered document back into its record and its chunks, whatever the format.

The fixtures are rendered by the corpus generator itself, so these tests pin the contract
between the two: what the generator writes, ingestion can read.
"""

import hashlib
import itertools
from copy import deepcopy
from datetime import date
from typing import Any

import pytest

from ingest_worker.prepare import DocumentRecord, UnreadableDocument, prepare
from kosha_corpus import render
from kosha_corpus.catalogue import Entry, Version
from kosha_corpus.sources import FrontMatter, Revision, Source
from kosha_domain.vocabulary import (
    Classification,
    Department,
    DocumentStatus,
    DocumentType,
    SourceFormat,
)

VERSION = Version(version="3.1", status=DocumentStatus.EFFECTIVE, effective_date=date(2026, 1, 12))

BODY = """\
## 1 Purpose

How the Bank identifies its Customers before it opens an Account.

## 4 Due diligence by risk category

Every Customer is placed in one risk category.

### 4.1 Standard due diligence

Collect one OVD and the PAN.

### 4.2 Enhanced Due Diligence

| Risk | Review |
|---|---|
| high | every 2 years |
| medium | every 8 years |

A PEP is always high risk.
"""

SOURCE = Source(
    front=FrontMatter(
        doc_code="CMP-SOP-004",
        version="3.1",
        review_due=date(2027, 1, 12),
        regulatory_refs=("Prevention of Money-laundering Act, 2002, s.12", "PML Rules, 2005"),
        tags=("cdd", "edd"),
        revision_history=(
            Revision(version="3.1", date=date(2026, 1, 12), summary="Re-cited to 2025 KYC."),
        ),
    ),
    body=BODY,
)


def _entry(source_format: SourceFormat) -> Entry:
    return Entry(
        doc_code="CMP-SOP-004",
        title="Customer Due Diligence and Enhanced Due Diligence SOP",
        department=Department.COMPLIANCE,
        doc_type=DocumentType.SOP,
        classification=Classification.CONFIDENTIAL,
        source_format=source_format,
        owner_role="Head of KYC Compliance",
        approver="Principal Officer",
        versions=(VERSION,),
        notes="Fixture.",
    )


def _rendered(source_format: SourceFormat) -> tuple[bytes, str]:
    entry = _entry(source_format)
    match source_format:
        case SourceFormat.MD:
            return render.markdown(entry, VERSION, SOURCE).encode(), "CMP-SOP-004@3.1.md"
        case SourceFormat.HTML:
            return render.html(entry, VERSION, SOURCE), "CMP-SOP-004@3.1.html"
        case SourceFormat.DOCX:
            return render.docx(entry, VERSION, SOURCE), "CMP-SOP-004@3.1.docx"
        case _:
            return render.pdf(entry, VERSION, SOURCE), "CMP-SOP-004@3.1.pdf"


FORMATS = [SourceFormat.MD, SourceFormat.HTML, SourceFormat.DOCX, SourceFormat.PDF]


@pytest.mark.parametrize("source_format", FORMATS)
def test_the_document_control_block_becomes_the_document_record(
    source_format: SourceFormat,
) -> None:
    data, filename = _rendered(source_format)

    prepared = prepare(data, filename)

    assert prepared.document == DocumentRecord(
        doc_code="CMP-SOP-004",
        title="Customer Due Diligence and Enhanced Due Diligence SOP",
        version="3.1",
        status=DocumentStatus.EFFECTIVE,
        effective_date=date(2026, 1, 12),
        review_due=date(2027, 1, 12),
        department=Department.COMPLIANCE,
        doc_type=DocumentType.SOP,
        owner_role="Head of KYC Compliance",
        approver="Principal Officer",
        classification=Classification.CONFIDENTIAL,
        source_format=source_format,
        regulatory_refs=("Prevention of Money-laundering Act, 2002, s.12", "PML Rules, 2005"),
        tags=("cdd", "edd"),
    )


@pytest.mark.parametrize("source_format", FORMATS)
def test_each_section_becomes_a_chunk_under_its_section_path(source_format: SourceFormat) -> None:
    data, filename = _rendered(source_format)

    chunks = prepare(data, filename).chunks

    assert [c.section_path for c in chunks] == [
        "Revision history",
        "1 Purpose",
        "4 Due diligence by risk category",
        "4 › 4.1 Standard due diligence",  # noqa: RUF001 (plan v0.2's separator)
        "4 › 4.2 Enhanced Due Diligence",  # noqa: RUF001
    ]
    assert [c.chunk_index for c in chunks] == [0, 1, 2, 3, 4]
    assert chunks[1].content == "How the Bank identifies its Customers before it opens an Account."
    assert chunks[4].content == (
        "| Risk | Review |\n"
        "|---|---|\n"
        "| high | every 2 years |\n"
        "| medium | every 8 years |\n"
        "\n"
        "A PEP is always high risk."
    )


def _markdown_document(body: str) -> bytes:
    source = Source(front=SOURCE.front, body=body)
    return render.markdown(_entry(SourceFormat.MD), VERSION, source).encode()


def test_a_long_section_is_split_at_paragraphs_with_an_overlap() -> None:
    # Twelve paragraphs of 400 characters: about 100 tokens each, 1,200 in all.
    paragraphs = [f"Paragraph {n:02d} " + "word " * 77 + "end." for n in range(12)]
    body = "## 5 Procedure\n\n" + "\n\n".join(paragraphs)

    chunks = prepare(_markdown_document(body), "CMP-SOP-004@3.1.md").chunks

    sections = [c for c in chunks if c.section_path == "5 Procedure"]
    assert len(sections) == 3
    for chunk in sections:
        assert chunk.token_count <= 600 + 80
    for before, after in itertools.pairwise(sections):
        overlap = after.content.split("\n\n", 1)[0]
        assert before.content.endswith(overlap)
        assert 60 <= len(overlap) / 4 <= 100
    seen = "\n\n".join(c.content for c in sections)
    assert [p for p in paragraphs if p in seen] == paragraphs


def test_a_table_is_kept_whole_even_when_it_is_long() -> None:
    rows = "\n".join(f"| row {n:03d} | {'value ' * 10}|" for n in range(60))  # ~1,000 tokens
    body = f"## 6 Thresholds\n\n| Row | Value |\n|---|---|\n{rows}\n"

    chunks = prepare(_markdown_document(body), "CMP-SOP-004@3.1.md").chunks

    tables = [c for c in chunks if c.section_path == "6 Thresholds"]
    assert len(tables) == 1
    assert tables[0].content.count("\n| row ") == 60


OPENAPI: dict[str, Any] = {
    "openapi": "3.1.0",
    "info": {
        "title": "Kosha Public API",
        "version": "2.4",
        "x-kosha-document": {"doc_code": "ENG-API-001", "version": "2.4"},
    },
    "paths": {
        "/v1/accounts/{account_id}": {
            "parameters": [{"name": "account_id", "in": "path", "required": True}],
            "get": {
                "operationId": "getAccount",
                "tags": ["Accounts"],
                "summary": "Get an account",
                "description": "Returns one account. Amounts are integer paise.",
                "responses": {"200": {"description": "The account."}},
            },
        },
        "/v1/payments": {
            "post": {
                "operationId": "createPayment",
                "summary": "Initiate a payout",
                "description": "Starts a UPI, IMPS or NEFT payout.",
                "parameters": [{"name": "Idempotency-Key", "in": "header", "required": True}],
                "responses": {
                    "201": {"description": "Accepted."},
                    "422": {"description": "Key reused with a different body."},
                },
            },
        },
    },
}


def test_an_api_reference_is_one_chunk_per_operation() -> None:
    entry = Entry(
        doc_code="ENG-API-001",
        title="Kosha Public API Reference",
        department=Department.ENGINEERING,
        doc_type=DocumentType.API_REFERENCE,
        classification=Classification.PUBLIC,
        source_format=SourceFormat.OPENAPI,
        owner_role="Head of Platform Engineering",
        approver="Chief Technology Officer",
        versions=(VERSION,),
        notes="Fixture.",
    )
    data = render.openapi(entry, VERSION.model_copy(update={"version": "2.4"}), deepcopy(OPENAPI))

    prepared = prepare(data, "ENG-API-001@2.4.yaml")

    assert (prepared.document.doc_code, prepared.document.version) == ("ENG-API-001", "2.4")
    assert prepared.document.doc_type is DocumentType.API_REFERENCE
    assert prepared.document.source_format is SourceFormat.OPENAPI
    assert [(c.section_path, c.content) for c in prepared.chunks] == [
        (
            "getAccount",
            "GET /v1/accounts/{account_id} (Accounts)\n\n"
            "Get an account\n\n"
            "Returns one account. Amounts are integer paise.\n\n"
            "Parameters: account_id (path, required)\n\n"
            "Responses: 200 The account.",
        ),
        (
            "createPayment",
            "POST /v1/payments\n\n"
            "Initiate a payout\n\n"
            "Starts a UPI, IMPS or NEFT payout.\n\n"
            "Parameters: Idempotency-Key (header, required)\n\n"
            "Responses: 201 Accepted.; 422 Key reused with a different body.",
        ),
    ]


def test_a_document_is_identified_by_the_sha256_of_its_bytes() -> None:
    data, filename = _rendered(SourceFormat.MD)

    assert prepare(data, filename).sha256 == hashlib.sha256(data).hexdigest()


@pytest.mark.parametrize(
    ("data", "filename", "reason"),
    [
        (b"## 1 Purpose\n\nNo control block.\n", "CMP-SOP-004@3.1.md", "document-control"),
        (b"%PDF-1.4 not really", "CMP-SOP-004@3.1.pdf", "cannot be read"),
        (b"openapi: 3.1.0\ninfo: {}\n", "ENG-API-001@2.4.yaml", "x-kosha-document"),
        (b"plain text", "notes.txt", "not a format"),
    ],
)
def test_a_file_that_can_never_be_a_document_is_refused_for_good(
    data: bytes, filename: str, reason: str
) -> None:
    with pytest.raises(UnreadableDocument, match=reason):
        prepare(data, filename)


def test_a_control_block_with_a_value_outside_the_vocabulary_is_refused() -> None:
    data, filename = _rendered(SourceFormat.MD)

    with pytest.raises(UnreadableDocument, match=r"[Cc]lassification"):
        prepare(
            data.replace(b"| Classification | Confidential |", b"| Classification | Secret |"),
            filename,
        )
