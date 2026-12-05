"""Turn one source file into the rows ingestion writes: its document record and its chunks.

A pure function of the file's bytes and name, so it is tested without a database or a queue.
A file that cannot become a document (no document-control block, an unknown format, a value
outside the vocabulary) raises ``UnreadableDocument``: a permanent failure, which a retry
cannot fix (async-messaging LLD §4).
"""

import hashlib
import re
from dataclasses import dataclass, field
from datetime import date
from pathlib import PurePath
from typing import Any, cast

import yaml

from ingest_worker.parse import (
    Block,
    Heading,
    Table,
    docx_blocks,
    html_blocks,
    markdown_blocks,
    pdf_blocks,
)
from kosha_domain.vocabulary import (
    Classification,
    Department,
    DocumentStatus,
    DocumentType,
    SourceFormat,
)


class UnreadableDocument(ValueError):  # noqa: N818 (a document, not an error of the code)
    """The file can never become a document; retrying will not change that."""


@dataclass(frozen=True)
class DocumentRecord:
    doc_code: str
    title: str
    version: str
    status: DocumentStatus
    effective_date: date
    review_due: date | None
    department: Department
    doc_type: DocumentType
    owner_role: str
    approver: str
    classification: Classification
    source_format: SourceFormat
    regulatory_refs: tuple[str, ...] = field(default=())
    tags: tuple[str, ...] = field(default=())


@dataclass(frozen=True)
class ChunkRecord:
    chunk_index: int
    section_path: str | None
    content: str
    token_count: int


@dataclass(frozen=True)
class PreparedDocument:
    document: DocumentRecord
    chunks: tuple[ChunkRecord, ...]
    sha256: str
    """Of the file's bytes: an unchanged file is recognised and skipped."""


SEPARATOR = " \u203a "  # plan v0.2's section-path separator (single right angle quote)
_NUMBER = re.compile(r"^(\d+(?:\.\d+)*)\s")


def token_estimate(text: str) -> int:
    """About four characters per token for English prose. Chunk sizing needs no more; the
    embedding call reports the exact usage that cost is counted from."""
    return max(1, -(-len(text) // 4))


def _table_text(table: Table) -> str:
    header, *rows = table.rows
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(row) + " |" for row in rows]
    return "\n".join(lines)


def _sections(blocks: list[Block]) -> list[tuple[str, list[str]]]:
    """``(section_path, parts)`` for each heading below the title, in order. Ancestors are
    named by their number when they have one, the innermost heading in full."""
    sections: list[tuple[str, list[str]]] = []
    stack: list[tuple[int, str]] = []
    for block in blocks:
        if isinstance(block, Heading):
            if block.level == 1:
                continue
            stack = [(level, text) for level, text in stack if level < block.level]
            stack.append((block.level, block.text))
            ancestors = [
                m.group(1) if (m := _NUMBER.match(text)) else text for _, text in stack[:-1]
            ]
            sections.append((SEPARATOR.join([*ancestors, block.text]), []))
        elif sections:
            sections[-1][1].append(_table_text(block) if isinstance(block, Table) else block.text)
    return sections


CHUNK_TOKENS = 600
OVERLAP_TOKENS = 80


def _overlap(content: str) -> str:
    """The last ``OVERLAP_TOKENS`` or so of ``content``, starting at a word."""
    tail = content[-OVERLAP_TOKENS * 4 :]
    return tail.split(" ", 1)[1] if " " in tail and len(content) > len(tail) else tail


def _split(parts: list[str]) -> list[str]:
    """Paragraphs packed into pieces of up to ``CHUNK_TOKENS``; each piece after the first
    opens with the end of the one before. A part is never cut, so a table stays whole."""
    pieces: list[str] = []
    current: list[str] = []
    for part in parts:
        if current and token_estimate("\n\n".join([*current, part])) > CHUNK_TOKENS:
            pieces.append("\n\n".join(current))
            current = [_overlap(pieces[-1])]
        current.append(part)
    pieces.append("\n\n".join(current))
    return pieces


def _chunks(blocks: list[Block]) -> tuple[ChunkRecord, ...]:
    chunks: list[ChunkRecord] = []
    for path, parts in _sections(blocks):
        if not parts:
            continue
        for content in _split(parts):
            chunks.append(ChunkRecord(len(chunks), path, content, token_estimate(content)))
    return tuple(chunks)


_CONTROL = "Document control"


def _value(label: str) -> str:
    """``Customer support`` → ``customer_support``: the generator's labels, back to values."""
    return label.strip().lower().replace(" ", "_")


def _record(blocks: list[Block], source_format: SourceFormat, filename: str) -> DocumentRecord:
    title = next((b.text for b in blocks if isinstance(b, Heading) and b.level == 1), None)
    control = next(
        (b for b in blocks if isinstance(b, Table) and b.rows and b.rows[0][0] == _CONTROL),
        None,
    )
    if title is None or control is None:
        msg = f"{filename}: no title and document-control block"
        raise UnreadableDocument(msg)
    fields = {row[0]: row[1] for row in control.rows[1:] if len(row) >= 2}  # noqa: PLR2004
    try:
        review_due = fields.get("Review due")
        return DocumentRecord(
            doc_code=fields["Document code"],
            title=title,
            version=fields["Version"],
            status=DocumentStatus(_value(fields["Status"])),
            effective_date=date.fromisoformat(fields["Effective date"]),
            review_due=date.fromisoformat(review_due) if review_due else None,
            department=Department(_value(fields["Department"])),
            doc_type=DocumentType(_value(fields["Document type"])),
            owner_role=fields["Owner"],
            approver=fields["Approver"],
            classification=Classification(_value(fields["Classification"])),
            source_format=source_format,
            regulatory_refs=tuple(
                r.strip() for r in fields.get("Regulatory references", "").split(";") if r.strip()
            ),
            tags=tuple(t.strip() for t in fields.get("Tags", "").split(",") if t.strip()),
        )
    except (KeyError, ValueError) as exc:
        msg = f"{filename}: document control is incomplete or invalid ({exc})"
        raise UnreadableDocument(msg) from exc


_METHODS = ("get", "put", "post", "patch", "delete", "options", "head", "trace")


def _ref(node: object) -> str | None:
    if not isinstance(node, dict):
        return None
    ref = cast("dict[str, object]", node).get("$ref")
    return None if ref is None else str(ref)


def _resolve(document: dict[str, Any], node: object) -> Any:
    """Follow a local ``$ref`` (``#/components/...``) to what it names."""
    current: Any = node
    while (ref := _ref(current)) is not None:
        target: Any = document
        for key in ref.removeprefix("#/").split("/"):
            target = target[key]
        current = target
    return current


def _operation_text(
    document: dict[str, Any], heading: str, item: dict[str, Any], op: dict[str, Any]
) -> str:
    tags = ", ".join(op.get("tags", ()))
    parts = [f"{heading} ({tags})" if tags else heading]
    parts += [str(op[key]).strip() for key in ("summary", "description") if op.get(key)]
    parameters = [
        _resolve(document, p) for p in (*item.get("parameters", ()), *op.get("parameters", ()))
    ]
    if parameters:
        described = [
            f"{p['name']} ({p['in']}{', required' if p.get('required') else ''})"
            for p in parameters
        ]
        parts.append("Parameters: " + ", ".join(described))
    responses = {
        code: _resolve(document, response) for code, response in op.get("responses", {}).items()
    }
    if responses:
        described = [f"{code} {r.get('description', '').strip()}" for code, r in responses.items()]
        parts.append("Responses: " + "; ".join(described))
    return "\n\n".join(parts)


def _openapi(data: bytes, filename: str) -> tuple[DocumentRecord, tuple[ChunkRecord, ...]]:
    try:
        document: dict[str, Any] = yaml.safe_load(data)
        control: dict[str, Any] = document["info"]["x-kosha-document"]
        effective = control["effective_date"]
        review_due = control.get("review_due")
        record = DocumentRecord(
            doc_code=str(control["doc_code"]),
            title=str(control["title"]),
            version=str(control["version"]),
            status=DocumentStatus(control["status"]),
            effective_date=effective
            if isinstance(effective, date)
            else date.fromisoformat(effective),
            review_due=review_due
            if isinstance(review_due, date | None)
            else date.fromisoformat(review_due),
            department=Department(control["department"]),
            doc_type=DocumentType(control["doc_type"]),
            owner_role=str(control["owner_role"]),
            approver=str(control["approver"]),
            classification=Classification(control["classification"]),
            source_format=SourceFormat.OPENAPI,
            regulatory_refs=tuple(str(r) for r in control.get("regulatory_refs", ())),
            tags=tuple(str(t) for t in control.get("tags", ())),
        )
    except (yaml.YAMLError, KeyError, TypeError, ValueError) as exc:
        msg = f"{filename}: not an OpenAPI document with x-kosha-document control ({exc})"
        raise UnreadableDocument(msg) from exc
    chunks: list[ChunkRecord] = []
    operations = [
        (f"{method.upper()} {path}", item, item[method])
        for path, item in document.get("paths", {}).items()
        for method in _METHODS
        if method in item
    ]
    operations += [
        (f"WEBHOOK {name}", item, item[method])
        for name, item in document.get("webhooks", {}).items()
        for method in _METHODS
        if method in item
    ]
    for heading, item, op in operations:
        content = _operation_text(document, heading, item, op)
        path = str(op.get("operationId", heading))
        chunks.append(ChunkRecord(len(chunks), path, content, token_estimate(content)))
    return record, tuple(chunks)


_FORMATS = {
    ".md": SourceFormat.MD,
    ".html": SourceFormat.HTML,
    ".docx": SourceFormat.DOCX,
    ".pdf": SourceFormat.PDF,
    ".yaml": SourceFormat.OPENAPI,
}


def _blocks(data: bytes, source_format: SourceFormat, filename: str) -> list[Block]:
    try:
        match source_format:
            case SourceFormat.HTML:
                return html_blocks(data.decode("utf-8"))
            case SourceFormat.DOCX:
                return docx_blocks(data)
            case SourceFormat.PDF:
                return pdf_blocks(data)
            case _:
                return markdown_blocks(data.decode("utf-8"))
    except Exception as exc:
        # Each reader fails in its own way on a damaged file (pdfminer, zipfile, lxml,
        # UnicodeDecodeError); all of them mean the same thing here.
        msg = f"{filename}: cannot be read as {source_format.value} ({type(exc).__name__})"
        raise UnreadableDocument(msg) from exc


def prepare(data: bytes, filename: str) -> PreparedDocument:
    """The document record and chunks in ``data``, a file named ``filename`` whose suffix
    says its format. Raises ``UnreadableDocument`` for a file that can never be a document."""
    source_format = _FORMATS.get(PurePath(filename).suffix.lower())
    if source_format is None:
        msg = f"{filename}: not a format ingestion reads"
        raise UnreadableDocument(msg)
    if source_format is SourceFormat.OPENAPI:
        record, chunks = _openapi(data, filename)
    else:
        blocks = _blocks(data, source_format, filename)
        record, chunks = _record(blocks, source_format, filename), _chunks(blocks)
    return PreparedDocument(record, chunks, hashlib.sha256(data).hexdigest())
