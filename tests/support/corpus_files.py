"""Small corpus files, rendered by the real generator, for the ingestion tests."""

from datetime import date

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


def corpus_file(
    doc_code: str,
    word: str,
    *,
    version: str = "1.0",
    status: DocumentStatus = DocumentStatus.EFFECTIVE,
    effective: date = date(2026, 3, 2),
    note: str = "",
) -> bytes:
    """A Markdown SOP whose section 4.2 mentions ``word``, a token unique to one test, followed
    by ``note`` if given."""
    entry = Entry(
        doc_code=doc_code,
        title="Alert Handling SOP",
        department=Department.COMPLIANCE,
        doc_type=DocumentType.SOP,
        classification=Classification.INTERNAL,
        source_format=SourceFormat.MD,
        owner_role="Head of Financial Crime Operations",
        approver="Principal Officer",
        versions=(),
        notes="",
    )
    the_version = Version(version=version, status=status, effective_date=effective)
    source = Source(
        front=FrontMatter(
            doc_code=doc_code,
            version=version,
            revision_history=(Revision(version=version, date=effective, summary="Issued."),),
        ),
        body=(
            "## 1 Purpose\n\nHow alerts are handled.\n\n"
            "## 4 Escalation\n\n"
            f"### 4.2 Enhanced review\n\nEscalate {word} alerts to the Principal Officer.\n"
            + (f"\n{note}\n" if note else "")
        ),
    )
    return render.markdown(entry, the_version, source).encode()
