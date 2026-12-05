"""The document-control block every rendered document opens with, whatever its format.

Ingestion reads it back into ``kb.documents``, so its labels and values are a contract: each
value label normalises to the vocabulary's value (lower case, spaces to underscores).
"""

from kosha_corpus.catalogue import Entry, Version
from kosha_corpus.sources import FrontMatter
from kosha_domain.vocabulary import DocumentType

DISCLAIMER = (
    "Kosha Financial and Nilgiri Bank are fictional. The regulations cited are real; "
    "nothing here is legal or compliance advice."
)

_TYPE_LABELS = {
    DocumentType.SOP: "SOP",
    DocumentType.FAQ: "FAQ",
    DocumentType.API_REFERENCE: "API reference",
}


def label(value: str) -> str:
    """``customer_support`` reads ``Customer support``."""
    return value.replace("_", " ").capitalize()


def control_rows(entry: Entry, version: Version, front: FrontMatter) -> list[tuple[str, str]]:
    rows = [
        ("Document code", entry.doc_code),
        ("Version", version.version),
        ("Status", label(version.status)),
        ("Effective date", version.effective_date.isoformat()),
    ]
    if front.review_due is not None:
        rows.append(("Review due", front.review_due.isoformat()))
    rows += [
        ("Department", label(entry.department)),
        ("Document type", _TYPE_LABELS.get(entry.doc_type, label(entry.doc_type))),
        ("Owner", entry.owner_role),
        ("Approver", entry.approver),
        ("Classification", label(entry.classification)),
    ]
    if front.regulatory_refs:
        rows.append(("Regulatory references", "; ".join(front.regulatory_refs)))
    if front.tags:
        rows.append(("Tags", ", ".join(front.tags)))
    return rows
