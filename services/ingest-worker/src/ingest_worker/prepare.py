"""Turn one source file into the rows ingestion writes: its document record and its chunks.

A pure function of the file's bytes and name, so it is tested without a database or a queue.
A file that cannot become a document (no document-control block, an unknown format, a value
outside the vocabulary) raises ``UnreadableDocument``: a permanent failure, which a retry
cannot fix (async-messaging LLD §4).
"""

import hashlib
import re
from dataclasses import dataclass, field, replace
from datetime import date
from pathlib import PurePath
from typing import Any, cast

import yaml

from ingest_worker.parse import (
    Block,
    Heading,
    LimitExceeded,
    Table,
    docx_blocks,
    html_blocks,
    markdown_blocks,
    pdf_blocks,
)
from ingest_worker.scan import chunk_signals, document_text, is_suspect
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
    injection_signals: tuple[str, ...] = ()
    """What the injection scanner found in ``content`` (``scan.injection_signals``)."""

    @property
    def injection_suspect(self) -> bool:
        return is_suspect(self.injection_signals)


@dataclass(frozen=True)
class PreparedDocument:
    document: DocumentRecord
    chunks: tuple[ChunkRecord, ...]
    sha256: str
    """Of the file's bytes: an unchanged file is recognised and skipped."""


MAX_FILE_BYTES = 10 * 1024 * 1024
"""The largest file ingestion reads; corpus files are tens of kilobytes."""


VERSION = re.compile(r"^[0-9]+(\.[0-9]+)*$")
DOC_CODE = re.compile(r"^[A-Z]{2,4}-[A-Z]{2,5}-[0-9]{3}$")
"""The database's own checks on ``kb.documents``, applied before a write can fail on them."""


def _checked(record: DocumentRecord, filename: str) -> DocumentRecord:
    if not DOC_CODE.match(record.doc_code):
        msg = f"{filename}: Document code {record.doc_code!r} is not like CMP-SOP-004"
        raise UnreadableDocument(msg)
    if not VERSION.match(record.version):
        msg = f"{filename}: Version {record.version!r} is not numbers separated by dots"
        raise UnreadableDocument(msg)
    return record


SEPARATOR = " \u203a "  # plan v0.2's section-path separator (single right angle quote)
_NUMBER = re.compile(r"^(\d+(?:\.\d+)*)\s")


def token_estimate(text: str) -> int:
    """About four characters per token for English prose. Chunk sizing needs no more; the
    embedding call reports the exact usage that cost is counted from."""
    return max(1, -(-len(text) // 4))


def _table_text(table: Table) -> str:
    header, *rows = table.rows  # callers skip tables without rows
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
            if isinstance(block, Table):
                if block.rows and any(block.rows[0]):  # an empty table says nothing
                    sections[-1][1].append(_table_text(block))
            elif block.text.strip():
                sections[-1][1].append(block.text)
    return sections


CHUNK_TOKENS = 600
OVERLAP_TOKENS = 80
MAX_CHUNK_TOKENS = 1_200
"""No chunk is larger: a paragraph or table above it is cut at sentences or rows first, so a
chunk always fits the embedding model's input and a ``tsvector``."""

_SENTENCE_END = re.compile(r"(?<=[.!?;:])\s+")


def _bounded(part: str) -> list[str]:
    """``part`` itself when it fits (``CHUNK_TOKENS``, or ``MAX_CHUNK_TOKENS`` for a table, which
    is worth keeping whole); otherwise pieces that fit, cut after sentences or between table
    rows (each piece repeating the header), and between words as a last resort."""
    is_table = _is_table(part)
    if token_estimate(part) <= (MAX_CHUNK_TOKENS if is_table else CHUNK_TOKENS):
        return [part]
    header = "\n".join(part.split("\n")[:2]) if is_table else ""
    units = part.split("\n")[2:] if is_table else _SENTENCE_END.split(part)
    joiner = "\n" if is_table else " "
    if not is_table and len(units) == 1:
        units = part.split(" ")
    pieces: list[str] = []
    current: list[str] = []
    for unit in units:
        candidate = joiner.join([*current, unit])
        if current and token_estimate(candidate) + token_estimate(header) > CHUNK_TOKENS:
            pieces.append(joiner.join(current))
            current = []
        current.append(unit)
    pieces.append(joiner.join(current))
    return [f"{header}\n{piece}" if is_table else piece for piece in pieces]


def _overlap(content: str) -> str:
    """The last ``OVERLAP_TOKENS`` or so of ``content``, starting at a word."""
    tail = content[-OVERLAP_TOKENS * 4 :]
    return tail.split(" ", 1)[1] if " " in tail and len(content) > len(tail) else tail


def _is_table(part: str) -> bool:
    return part.startswith("| ")


def _split(parts: list[str]) -> list[str]:
    """Parts (paragraphs and tables, each already within its bound) packed into pieces of up
    to ``CHUNK_TOKENS``. Where a piece breaks between two paragraphs, the next piece opens with
    the end of the one before; a table piece never carries an overlap, so it opens with its
    header."""
    pieces: list[str] = []
    current: list[str] = []
    for part in (piece for whole in parts for piece in _bounded(whole)):
        if current and token_estimate("\n\n".join([*current, part])) > CHUNK_TOKENS:
            pieces.append("\n\n".join(current))
            prose = not _is_table(current[-1]) and not _is_table(part)
            current = [_overlap(pieces[-1])] if prose else []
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
        (
            b
            for b in blocks
            if isinstance(b, Table) and b.rows and b.rows[0] and b.rows[0][0] == _CONTROL
        ),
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
    """Follow a local ``$ref`` (``#/components/...``) to what it names. A reference to another
    file, or a chain that comes back on itself, is a ``KeyError``, which makes the document
    unreadable."""
    current: Any = node
    seen: set[str] = set()
    while (ref := _ref(current)) is not None:
        if not ref.startswith("#/") or ref in seen:
            raise KeyError(ref)
        seen.add(ref)
        target: Any = document
        for key in ref.removeprefix("#/").split("/"):
            target = target[key.replace("~1", "/").replace("~0", "~")]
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
        described: list[str] = []
        size = sum(len(part) for part in parts)
        for code, response in responses.items():
            text = str(response.get("description", "")).strip()
            size += len(text)
            if size > MAX_TEXT_CHARS:  # measured before the text is built, not after
                msg = f"an operation expands into more than {MAX_TEXT_CHARS:,} characters of text"
                raise LimitExceeded(msg)
            described.append(f"{code} {text}")
        parts.append("Responses: " + "; ".join(described))
    return "\n\n".join(parts)


MAX_TEXT_CHARS = 1_000_000
"""The most text one document may become: about 250,000 tokens, a twentieth of the daily
embedding cap, so no one file can spend it. References (an OpenAPI ``$ref`` written out at
each use) can turn a small file into far more; corpus documents are tens of kilobytes."""


def _check_text(chunks: list[ChunkRecord], filename: str = "") -> None:
    total = sum(len(c.content) for c in chunks)
    if total > MAX_TEXT_CHARS:
        where = f"{filename}: " if filename else ""
        msg = f"{where}expands into more than {MAX_TEXT_CHARS:,} characters of text"
        raise LimitExceeded(msg)


def _operations(document: dict[str, Any]) -> list[ChunkRecord]:
    chunks: list[ChunkRecord] = []
    paths: dict[str, Any] = document.get("paths") or {}
    webhooks: dict[str, Any] = document.get("webhooks") or {}
    operations: list[tuple[str, Any, Any]] = [
        (f"{method.upper()} {path}", item, item[method])
        for path, item in paths.items()
        for method in _METHODS
        if method in item
    ]
    operations += [
        (f"WEBHOOK {name}", item, item[method])
        for name, item in webhooks.items()
        for method in _METHODS
        if method in item
    ]
    total = 0
    for heading, item, op in operations:
        path = str(op.get("operationId", heading))
        text = _operation_text(document, heading, item, op)
        total += len(text)
        if total > MAX_TEXT_CHARS:
            msg = f"expands into more than {MAX_TEXT_CHARS:,} characters of text"
            raise LimitExceeded(msg)
        for content in _split([text]):
            chunks.append(ChunkRecord(len(chunks), path, content, token_estimate(content)))
    return chunks


def _openapi(data: bytes, filename: str) -> tuple[DocumentRecord, tuple[ChunkRecord, ...]]:
    try:
        document: dict[str, Any] = _yaml(data)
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
    except (yaml.YAMLError, KeyError, TypeError, ValueError, RecursionError) as exc:
        msg = f"{filename}: not an OpenAPI document with x-kosha-document control ({_why(exc)})"
        raise UnreadableDocument(msg) from exc
    try:
        chunks = _operations(document)
    except (KeyError, TypeError, AttributeError, ValueError, RecursionError) as exc:
        msg = f"{filename}: an operation cannot be read ({_why(exc)})"
        raise UnreadableDocument(msg) from exc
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
        msg = f"{filename}: cannot be read as {source_format.value} ({_why(exc)})"
        raise UnreadableDocument(msg) from exc


def _why(exc: BaseException) -> str:
    """What to say about a parser's failure. Parsers quote the offending line of the file,
    and a restricted document's text must not reach a log, so only the kind of failure is
    named, unless it is one of ingestion's own limits, which names only sizes."""
    return str(exc) if isinstance(exc, LimitExceeded) else type(exc).__name__


def _yaml(data: bytes) -> Any:
    """``data`` parsed as YAML without aliases: an alias is a reference, and a few hundred
    bytes of nested aliases expand to gigabytes once the document is turned into text."""
    for event in yaml.parse(data, Loader=yaml.SafeLoader):
        if isinstance(event, yaml.AliasEvent):
            msg = "YAML aliases are not accepted"
            raise LimitExceeded(msg)
    return yaml.safe_load(data)


def prepare(data: bytes, filename: str) -> PreparedDocument:
    """The document record and chunks in ``data``, a file named ``filename`` whose suffix
    says its format. Raises ``UnreadableDocument`` for a file that can never be a document."""
    if len(data) > MAX_FILE_BYTES:
        msg = f"{filename}: {len(data):,} bytes, larger than {MAX_FILE_BYTES:,}"
        raise UnreadableDocument(msg)
    source_format = _FORMATS.get(PurePath(filename).suffix.lower())
    if source_format is None:
        msg = f"{filename}: not a format ingestion reads"
        raise UnreadableDocument(msg)
    if source_format is SourceFormat.OPENAPI:
        record, chunks = _openapi(data, filename)
    else:
        blocks = _blocks(data, source_format, filename)
        record, chunks = _record(blocks, source_format, filename), _chunks(blocks)
    try:
        _check_text(list(chunks), filename)
    except LimitExceeded as exc:  # the file's size, so a refusal (permanent), not an error
        raise UnreadableDocument(str(exc)) from exc
    if not chunks:
        msg = f"{filename}: no sections below the title, so nothing to retrieve"
        raise UnreadableDocument(msg)
    document = document_text(
        record.title,
        record.owner_role,
        tags=record.tags,
        regulatory_refs=record.regulatory_refs,
    )
    scanned = tuple(
        replace(
            chunk,
            injection_signals=chunk_signals(document, chunk.section_path, chunk.content),
        )
        for chunk in chunks
    )
    return PreparedDocument(_checked(record, filename), scanned, hashlib.sha256(data).hexdigest())
