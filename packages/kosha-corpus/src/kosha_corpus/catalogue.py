"""The catalogue: which documents exist, and each one's identity and versions."""

import tomllib
from datetime import date
from pathlib import Path

from pydantic import BaseModel, ConfigDict

from kosha_domain.vocabulary import (
    Classification,
    Department,
    DocumentStatus,
    DocumentType,
    SourceFormat,
)


class _Frozen(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class Version(_Frozen):
    version: str
    status: DocumentStatus
    effective_date: date


class Entry(_Frozen):
    doc_code: str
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
