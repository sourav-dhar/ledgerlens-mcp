"""`build_corpus` renders every catalogued version from its source, the same way every time."""

from pathlib import Path
from textwrap import dedent

import pytest

from kosha_corpus.__main__ import main
from kosha_corpus.build import build_corpus

CATALOGUE = dedent("""\
    [[documents]]
    doc_code = "CMP-SOP-004"
    title = "Customer Due Diligence and Enhanced Due Diligence SOP"
    department = "compliance"
    doc_type = "sop"
    classification = "confidential"
    source_format = "md"
    owner_role = "Head of KYC Compliance"
    approver = "Principal Officer"
    versions = [{ version = "3.1", status = "effective", effective_date = 2026-01-12 }]
    notes = "Fixture."
""")

SOURCE = dedent("""\
    ---
    doc_code: CMP-SOP-004
    version: "3.1"
    review_due: 2027-01-12
    regulatory_refs:
      - "Prevention of Money-laundering Act, 2002, s.12"
    tags: [cdd, edd]
    revision_history:
      - { version: "3.1", date: 2026-01-12, summary: "Re-cited to the 2025 KYC Directions." }
    ---

    ## 1 Purpose

    How the Bank identifies its Customers.

    ### 4.2 Enhanced Due Diligence

    | Risk | Review |
    |---|---|
    | high | every 2 years |
""")


DISCLAIMER = (
    "Kosha Financial and Nilgiri Bank are fictional. "
    "The regulations cited are real; nothing here is legal or compliance advice."
)


OPENAPI = dedent("""\
    openapi: 3.1.0
    info:
      title: Kosha Public API
      version: "2.4"
      x-kosha-document:
        doc_code: CMP-SOP-004
        version: "3.1"
        review_due: 2027-01-12
    paths:
      /v1/accounts:
        get:
          operationId: listAccounts
          summary: List accounts
          description: Lists the accounts the client may see.
          responses:
            "200":
              description: The accounts.
""")


def _library(root: Path, source_format: str = "md") -> tuple[Path, Path]:
    catalogue = root / "catalogue.toml"
    catalogue.write_text(
        CATALOGUE.replace('source_format = "md"', f'source_format = "{source_format}"'),
        encoding="utf-8",
    )
    sources = root / "sources"
    (sources / "compliance").mkdir(parents=True)
    if source_format == "openapi":
        (sources / "compliance" / "CMP-SOP-004@3.1.yaml").write_text(OPENAPI, encoding="utf-8")
    else:
        (sources / "compliance" / "CMP-SOP-004@3.1.md").write_text(SOURCE, encoding="utf-8")
    return catalogue, sources


@pytest.mark.parametrize(
    ("source_format", "suffix"),
    [("md", "md"), ("html", "html"), ("pdf", "pdf"), ("docx", "docx"), ("openapi", "yaml")],
)
def test_every_format_builds_to_the_same_bytes_every_time(
    tmp_path: Path, source_format: str, suffix: str
) -> None:
    catalogue, sources = _library(tmp_path, source_format)

    build_corpus(catalogue=catalogue, sources=sources, out=tmp_path / "first")
    build_corpus(catalogue=catalogue, sources=sources, out=tmp_path / "second")

    name = Path("compliance") / f"CMP-SOP-004@3.1.{suffix}"
    first = (tmp_path / "first" / name).read_bytes()
    assert first
    assert first == (tmp_path / "second" / name).read_bytes()
    assert [p.name for p in (tmp_path / "first").rglob("*") if p.is_file()] == [name.name]


def test_a_markdown_document_opens_with_its_title_and_document_control(tmp_path: Path) -> None:
    catalogue, sources = _library(tmp_path)

    build_corpus(catalogue=catalogue, sources=sources, out=tmp_path / "corpus")

    rendered = (tmp_path / "corpus" / "compliance" / "CMP-SOP-004@3.1.md").read_text("utf-8")
    assert rendered == dedent("""\
        # Customer Due Diligence and Enhanced Due Diligence SOP

        | Document control | |
        |---|---|
        | Document code | CMP-SOP-004 |
        | Version | 3.1 |
        | Status | Effective |
        | Effective date | 2026-01-12 |
        | Review due | 2027-01-12 |
        | Department | Compliance |
        | Document type | SOP |
        | Owner | Head of KYC Compliance |
        | Approver | Principal Officer |
        | Classification | Confidential |
        | Regulatory references | Prevention of Money-laundering Act, 2002, s.12 |
        | Tags | cdd, edd |

        > {disclaimer}

        ## Revision history

        | Version | Date | Summary |
        |---|---|---|
        | 3.1 | 2026-01-12 | Re-cited to the 2025 KYC Directions. |

        ## 1 Purpose

        How the Bank identifies its Customers.

        ### 4.2 Enhanced Due Diligence

        | Risk | Review |
        |---|---|
        | high | every 2 years |
    """).format(disclaimer=DISCLAIMER)


def test_a_source_that_breaks_the_rules_is_refused_by_name(tmp_path: Path) -> None:
    catalogue, sources = _library(tmp_path)
    source = sources / "compliance" / "CMP-SOP-004@3.1.md"
    source.write_text(SOURCE.replace("tags: [cdd, edd]", "tags: [cdd, 1930]"), encoding="utf-8")

    with pytest.raises(ValueError, match=r"CMP-SOP-004@3\.1\.md: .*tags"):
        build_corpus(catalogue=catalogue, sources=sources, out=tmp_path / "corpus")


def test_a_source_must_name_the_version_it_is_filed_under(tmp_path: Path) -> None:
    catalogue, sources = _library(tmp_path)
    source = sources / "compliance" / "CMP-SOP-004@3.1.md"
    source.write_text(SOURCE.replace('version: "3.1"', 'version: "3.0"'), encoding="utf-8")

    with pytest.raises(
        ValueError, match=r"CMP-SOP-004@3\.1\.md: front matter says CMP-SOP-004@3\.0"
    ):
        build_corpus(catalogue=catalogue, sources=sources, out=tmp_path / "corpus")


def test_a_revision_history_must_open_with_this_version_on_its_effective_date(
    tmp_path: Path,
) -> None:
    catalogue, sources = _library(tmp_path)
    source = sources / "compliance" / "CMP-SOP-004@3.1.md"
    source.write_text(SOURCE.replace("date: 2026-01-12", "date: 2026-01-19"), encoding="utf-8")

    with pytest.raises(ValueError, match=r"CMP-SOP-004@3\.1: revision history opens with 3\.1"):
        build_corpus(catalogue=catalogue, sources=sources, out=tmp_path / "corpus")


def test_a_rebuild_drops_a_version_that_is_no_longer_catalogued(tmp_path: Path) -> None:
    catalogue, sources = _library(tmp_path)
    out = tmp_path / "corpus"
    stale = out / "compliance" / "CMP-SOP-004@3.0.md"
    stale.parent.mkdir(parents=True)
    stale.write_text("an old rendering", encoding="utf-8")
    unrelated = out / "README.md"
    unrelated.write_text("not the build's", encoding="utf-8")

    build_corpus(catalogue=catalogue, sources=sources, out=out)

    assert not stale.exists()
    assert unrelated.exists()


def test_the_command_builds_the_committed_corpus(tmp_path: Path) -> None:
    main(["--out", str(tmp_path)])

    assert len([p for p in tmp_path.rglob("*@*.*") if p.is_file()]) == 85


@pytest.mark.parametrize(
    ("field", "value"),
    [("doc_code", "CMP-SOP-04"), ("version", "v3.1")],
)
def test_the_catalogue_refuses_what_the_database_would(
    tmp_path: Path, field: str, value: str
) -> None:
    catalogue, sources = _library(tmp_path)
    original = {"doc_code": "CMP-SOP-004", "version": "3.1"}[field]
    text = catalogue.read_text("utf-8").replace(f'"{original}"', f'"{value}"', 1)
    catalogue.write_text(text, encoding="utf-8")

    with pytest.raises(ValueError, match=field):
        build_corpus(catalogue=catalogue, sources=sources, out=tmp_path / "corpus")


def test_an_api_reference_cannot_overrule_its_catalogue_entry(tmp_path: Path) -> None:
    catalogue, sources = _library(tmp_path, "openapi")
    source = sources / "compliance" / "CMP-SOP-004@3.1.yaml"
    source.write_text(
        OPENAPI.replace('version: "3.1"\n', 'version: "3.1"\n    classification: public\n', 1),
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="classification"):
        build_corpus(catalogue=catalogue, sources=sources, out=tmp_path / "corpus")
