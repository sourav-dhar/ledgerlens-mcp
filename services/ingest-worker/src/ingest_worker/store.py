"""Write a prepared document into ``kb.documents`` and ``kb.chunks``, in one transaction.

Runs as ``kosha_ingest`` (revision 0009), the only role that may write the knowledge base.
The transaction makes each outcome all or nothing: a reader sees the old chunks or the new
ones, never a mix, and a new effective version and its predecessor's demotion to superseded
commit together, so a document never has two effective versions or none.
"""

import logging
from collections.abc import Callable, Sequence
from enum import StrEnum

import psycopg
from psycopg.rows import dict_row, tuple_row
from psycopg.types.json import Jsonb

from ingest_worker.prepare import PreparedDocument
from ingest_worker.scan import SCANNER_VERSION, chunk_signals, document_text, is_suspect
from kosha_domain.ids import IdPrefix, new_id
from kosha_domain.vocabulary import DocumentStatus

logger = logging.getLogger(__name__)

ROLE = "kosha_ingest"
CONSUMER = "ingest-worker"
"""This consumer's name in ``ops.processed_events``, which other consumers share."""


class Outcome(StrEnum):
    INGESTED = "ingested"
    """A version not seen before."""
    REPLACED = "replaced"
    """The same version with different bytes: its record and chunks replaced."""
    UNCHANGED = "unchanged"
    """The same bytes as the stored version: nothing written."""
    DUPLICATE = "duplicate"
    """The event was applied before (SQS delivers at least once): nothing written."""
    STALE = "stale"
    """A newer upload of the same object has replaced the one the event announced: nothing
    written, because the newer upload's own event will write it."""


def _version_key(version: str) -> tuple[int, ...]:
    return tuple(int(part) for part in version.split("."))


_FIND = """
    SELECT d.doc_id, d.sha256,
           EXISTS (SELECT 1 FROM kb.chunks c WHERE c.doc_id = d.doc_id AND c.embedding IS NULL)
               AS missing_vectors,
           EXISTS (SELECT 1 FROM kb.chunks c WHERE c.doc_id = d.doc_id
                   AND CASE WHEN jsonb_typeof(c.metadata->'scanner_version') = 'number'
                            THEN (c.metadata->>'scanner_version')::numeric ELSE 0
                       END < %(scanner_version)s)
               AS stale_scan
    FROM kb.documents d
    WHERE d.doc_code = %(doc_code)s AND d.version = %(version)s
    FOR UPDATE OF d
"""

_UPDATE = """
    UPDATE kb.documents SET
    title = %(title)s, department = %(department)s, doc_type = %(doc_type)s,
    status = %(status)s, effective_date = %(effective_date)s, review_due = %(review_due)s,
    owner_role = %(owner_role)s, approver = %(approver)s,
    classification = %(classification)s, source_format = %(source_format)s,
    s3_uri = %(s3_uri)s, sha256 = %(sha256)s, regulatory_refs = %(regulatory_refs)s,
    tags = %(tags)s, supersedes_doc_id = %(supersedes_doc_id)s
    WHERE doc_id = %(doc_id)s
"""

_INSERT = """
    INSERT INTO kb.documents (
        doc_id, doc_code, version, title, department, doc_type, status, effective_date,
        review_due, owner_role, approver, classification, source_format, s3_uri, sha256,
        regulatory_refs, tags, supersedes_doc_id
    ) VALUES (
        %(doc_id)s, %(doc_code)s, %(version)s, %(title)s, %(department)s, %(doc_type)s,
        %(status)s, %(effective_date)s, %(review_due)s, %(owner_role)s, %(approver)s,
        %(classification)s, %(source_format)s, %(s3_uri)s, %(sha256)s, %(regulatory_refs)s,
        %(tags)s, %(supersedes_doc_id)s
    )
"""

_CHUNK = """
    INSERT INTO kb.chunks (
        chunk_id, doc_id, classification, chunk_index, section_path, content, token_count,
        metadata, embedding
    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s::vector)
"""


def _settle_versions(
    conn: psycopg.Connection, prepared: PreparedDocument
) -> tuple[str, str | None, str | None]:
    """The status to store this version with, the version it supersedes, and the version
    that supersedes it (when that one arrived first).

    Locks the code's other versions. A newer effective version keeps its place, so an older
    file delivered late is stored as superseded; an older effective version is demoted now,
    before this one is written, because the index allows one effective version per code.
    """
    record = prepared.document
    others = conn.execute(
        "SELECT doc_id, version, status FROM kb.documents"
        " WHERE doc_code = %s AND version <> %s ORDER BY doc_id FOR UPDATE",
        [record.doc_code, record.version],
    ).fetchall()
    mine = _version_key(record.version)
    older = [o for o in others if _version_key(o[1]) < mine]
    status = record.status
    newer_effective = any(
        o[2] == DocumentStatus.EFFECTIVE and _version_key(o[1]) > mine for o in others
    )
    if status is DocumentStatus.EFFECTIVE and newer_effective:
        status = DocumentStatus.SUPERSEDED
    if status is DocumentStatus.EFFECTIVE:
        for other_id, _, other_status in older:
            if other_status == DocumentStatus.EFFECTIVE:
                conn.execute(
                    "UPDATE kb.documents SET status = 'superseded' WHERE doc_id = %s", [other_id]
                )
    newer = [o for o in others if _version_key(o[1]) > mine]
    previous = max(older, key=lambda o: _version_key(o[1]))[0] if older else None
    following = min(newer, key=lambda o: _version_key(o[1]))[0] if newer else None
    return status.value, previous, following


def _as_ingest(conn: psycopg.Connection) -> None:
    """Act as ``kosha_ingest`` for the rest of the transaction, with its time limits."""
    conn.execute(
        "SELECT set_config('role', %s, true), set_config('statement_timeout', '30s', true),"
        " set_config('lock_timeout', '10s', true)",
        [ROLE],
    )


def _literal(vector: Sequence[float]) -> str:
    """pgvector's text form, cast to ``vector`` in the statement."""
    return "[" + ",".join(repr(float(value)) for value in vector) + "]"


def _marks(signals: Sequence[str]) -> dict[str, object]:
    """What the injection scanner found in a chunk, as stored in ``kb.chunks.metadata`` (RAG
    LLD §4); core-api reports ``injection_suspect`` with every passage. Every key is written
    every time, so a rescan replaces what an older scanner found rather than adding to it."""
    return {
        "scanner_version": SCANNER_VERSION,
        "injection_suspect": is_suspect(signals),
        "injection_signals": list(signals),
    }


def _rescan(conn: psycopg.Connection, doc_id: str) -> None:
    """Scan an unchanged document's stored chunks again with this scanner, keeping their
    text and vectors: a better scanner reaches stored documents without paying to embed them
    again. The stored rows are what callers read, so they are what is scanned, by id."""
    cursor = conn.cursor(row_factory=tuple_row)
    [(title, owner_role, tags, regulatory_refs)] = cursor.execute(
        "SELECT title, owner_role, tags, regulatory_refs FROM kb.documents WHERE doc_id = %s",
        [doc_id],
    ).fetchall()
    document = document_text(
        title, owner_role or "", tags=tags or (), regulatory_refs=regulatory_refs or ()
    )
    stored = cursor.execute(
        "SELECT chunk_id, section_path, content FROM kb.chunks WHERE doc_id = %s", [doc_id]
    ).fetchall()
    cursor.executemany(
        "UPDATE kb.chunks SET metadata = (metadata - 'scanner') || %s WHERE chunk_id = %s",
        [
            (Jsonb(_marks(chunk_signals(document, section_path, content))), chunk_id)
            for chunk_id, section_path, content in stored
        ],
    )
    logger.info("rescanned %d chunks of %s", len(stored), doc_id)


def needs_write(conn: psycopg.Connection, prepared: PreparedDocument) -> bool:
    """Whether ``ingest`` would write anything for ``prepared``: no stored version with these
    bytes, or one with chunks still waiting for vectors. Callers ask before paying to embed;
    ``ingest`` decides again under the lock."""
    record = prepared.document
    with conn.transaction():
        _as_ingest(conn)
        found = conn.execute(
            "SELECT d.sha256 = %s AND NOT EXISTS (SELECT 1 FROM kb.chunks c"
            " WHERE c.doc_id = d.doc_id AND c.embedding IS NULL)"
            " FROM kb.documents d WHERE d.doc_code = %s AND d.version = %s",
            [prepared.sha256, record.doc_code, record.version],
        ).fetchone()
    return found is None or not found[0]


def seen(conn: psycopg.Connection, event_id: str) -> bool:
    """Whether this consumer has applied ``event_id`` already (a cheap check before any work;
    ``ingest`` decides for certain, in its transaction)."""
    with conn.transaction():
        _as_ingest(conn)
        found = conn.execute(
            "SELECT 1 FROM ops.processed_events WHERE consumer = %s AND event_id = %s",
            [CONSUMER, event_id],
        ).fetchone()
    return found is not None


def ingest(
    conn: psycopg.Connection,
    prepared: PreparedDocument,
    *,
    s3_uri: str,
    event_id: str | None = None,
    is_current: Callable[[], bool] | None = None,
    vectors: Sequence[Sequence[float]] | None = None,
) -> Outcome:
    """Store ``prepared`` unless the same bytes are already stored for its version.

    With ``event_id``, the event is recorded in ``ops.processed_events`` in the same
    transaction, and an event already recorded changes nothing: a redelivery cannot apply a
    stale object over a newer one. ``is_current`` is asked while the code's lock is held:
    an event whose object has since been replaced writes nothing (``STALE``).

    ``vectors`` holds one embedding per chunk, in order. A stored version some of whose chunks
    have no vector is rewritten when vectors are given, even if its bytes are unchanged: that
    is how a corpus loaded before embeddings existed gets them."""
    if vectors is not None and len(vectors) != len(prepared.chunks):
        msg = f"{len(vectors)} vectors for {len(prepared.chunks)} chunks"
        raise ValueError(msg)
    record = prepared.document
    params: dict[str, object] = {
        "doc_code": record.doc_code,
        "version": record.version,
        "scanner_version": SCANNER_VERSION,
        "title": record.title,
        "department": record.department.value,
        "doc_type": record.doc_type.value,
        "status": record.status.value,
        "effective_date": record.effective_date,
        "review_due": record.review_due,
        "owner_role": record.owner_role,
        "approver": record.approver,
        "classification": record.classification.value,
        "source_format": record.source_format.value,
        "s3_uri": s3_uri,
        "sha256": prepared.sha256,
        "regulatory_refs": list(record.regulatory_refs),
        "tags": list(record.tags),
    }
    with conn.transaction():
        _as_ingest(conn)
        # Every version of one code takes its turn: two ingests of a code would otherwise
        # lock each other's rows in opposite orders, or both insert an effective version.
        conn.execute("SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))", [record.doc_code])
        if event_id is not None:
            first = conn.execute(
                "INSERT INTO ops.processed_events (consumer, event_id) VALUES (%s, %s)"
                " ON CONFLICT DO NOTHING RETURNING event_id",
                [CONSUMER, event_id],
            ).fetchone()
            if first is None:
                return Outcome.DUPLICATE
        if is_current is not None and not is_current():
            return Outcome.STALE
        found = conn.cursor(row_factory=dict_row).execute(_FIND, params).fetchone()
        if (
            found is not None
            and found["sha256"] == prepared.sha256
            and not (found["missing_vectors"] and vectors is not None)
        ):
            if found["stale_scan"]:
                _rescan(conn, found["doc_id"])
            return Outcome.UNCHANGED
        params["status"], params["supersedes_doc_id"], following = _settle_versions(conn, prepared)
        if found is None:
            doc_id = new_id(IdPrefix.DOCUMENT)
            conn.execute(_INSERT, {**params, "doc_id": doc_id})
            outcome = Outcome.INGESTED
        else:
            doc_id = str(found["doc_id"])
            conn.execute(_UPDATE, {**params, "doc_id": doc_id})
            conn.execute("DELETE FROM kb.chunks WHERE doc_id = %s", [doc_id])
            outcome = Outcome.REPLACED
        if following is not None:  # a newer version arrived first; this is its predecessor
            conn.execute(
                "UPDATE kb.documents SET supersedes_doc_id = %s WHERE doc_id = %s",
                [doc_id, following],
            )
        with conn.cursor() as cursor:
            cursor.executemany(
                _CHUNK,
                [
                    (
                        new_id(IdPrefix.CHUNK),
                        doc_id,
                        record.classification.value,
                        chunk.chunk_index,
                        chunk.section_path,
                        chunk.content,
                        chunk.token_count,
                        Jsonb(_marks(chunk.injection_signals)),
                        None if vectors is None else _literal(vectors[chunk.chunk_index]),
                    )
                    for chunk in prepared.chunks
                ],
            )
    return outcome
