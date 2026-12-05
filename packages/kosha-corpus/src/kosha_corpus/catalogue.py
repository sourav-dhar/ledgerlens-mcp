"""The catalogue: which documents exist, and each one's identity and versions."""

import tomllib
from datetime import date
from pathlib import Path
from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints

from kosha_domain.vocabulary import (
    Classification,
    Department,
    DocumentStatus,
    DocumentType,
    SourceFormat,
)


class _Frozen(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


# The database's checks on kb.documents (revision 0004), so the generator cannot emit a file
# that ingestion would have to refuse.
DocCode = Annotated[str, StringConstraints(pattern=r"^[A-Z]{2,4}-[A-Z]{2,5}-[0-9]{3}$")]
VersionNumber = Annotated[str, StringConstraints(pattern=r"^[0-9]+(\.[0-9]+)*$")]


class Version(_Frozen):
    version: VersionNumber
    status: DocumentStatus
    effective_date: date


class Entry(_Frozen):
    doc_code: DocCode
    title: str
    department: Department
    doc_type: DocumentType
    classification: Classification
    source_format: SourceFormat
    owner_role: str
    approver: str
    versions: tuple[Version, ...]
    notes: str


class _Catalogue(_Frozen):
    documents: tuple[Entry, ...]


def load_catalogue(path: Path) -> tuple[Entry, ...]:
    with path.open("rb") as file:
        return _Catalogue.model_validate(tomllib.load(file)).documents
