"""Read an untrusted file in a child process that has a memory and a CPU limit.

A parser is a large surface: pdfminer applies whatever filter chain a PDF names (Flate twice
over, LZW, RunLength), zipfile inflates whatever a DOCX member claims, and each can be made to
allocate gigabytes or loop from a file of a few hundred bytes. Checking every encoding in
advance is a game of catch-up, so the worker does not try: it parses in a child whose address
space and CPU time are capped, and a child that hits either limit is a refusal, a permanent
failure, while the worker carries on with the rest of the batch.

``RLIMIT_AS`` is enforced by Linux (Lambda, the container image, CI); macOS ignores it, so a
developer's Mac gets the time limit only. Children start from a fork server that has already
imported the parsers, so each file costs a fork, not an interpreter start.
"""

import contextlib
import multiprocessing
import resource
import sys
from collections.abc import Callable
from dataclasses import dataclass
from multiprocessing.connection import Connection
from typing import Any

from ingest_worker.prepare import PreparedDocument, UnreadableDocument, prepare

MEMORY_BYTES = 1536 * 1024 * 1024
"""Address space for one parse: corpus files need a small fraction of it."""
CPU_S = 30
"""CPU time for one parse; the largest corpus PDF takes well under a second."""

type Work = Callable[[bytes, str], PreparedDocument]


def _context() -> Any:
    if sys.platform == "linux":
        context = multiprocessing.get_context("forkserver")
        context.set_forkserver_preload(["ingest_worker.prepare"])
        return context
    return multiprocessing.get_context("spawn")


@dataclass(frozen=True)
class _Job:
    data: bytes
    filename: str
    memory_bytes: int
    cpu_s: int
    work: Work


def _child(reply: Connection, job: _Job) -> None:
    limits = ((resource.RLIMIT_AS, job.memory_bytes), (resource.RLIMIT_CPU, job.cpu_s))
    for limit, value in limits:
        # macOS refuses RLIMIT_AS; its CPU limit and the parent's timer still apply.
        with contextlib.suppress(ValueError, OSError):
            resource.setrlimit(limit, (value, value))
    try:
        reply.send(("ok", job.work(job.data, job.filename)))
    except UnreadableDocument as exc:
        reply.send(("unreadable", str(exc)))
    except MemoryError:
        reply.send(("memory", ""))
    except Exception as exc:  # anything else is reported by kind, never by the file's text
        reply.send(("error", type(exc).__name__))


def prepare_isolated(
    data: bytes,
    filename: str,
    *,
    memory_bytes: int = MEMORY_BYTES,
    cpu_s: int = CPU_S,
    _work: Work = prepare,
) -> PreparedDocument:
    """``prepare(data, filename)``, run in a limited child process. Raises
    ``UnreadableDocument`` when the file is not a document or needs more memory or time than
    allowed; ``RuntimeError`` when the child fails for another reason (transient)."""
    context = _context()
    receiver, sender = context.Pipe(duplex=False)
    child = context.Process(
        target=_child,
        args=(sender, _Job(data, filename, memory_bytes, cpu_s, _work)),
        daemon=True,
    )
    child.start()
    sender.close()
    try:
        if not receiver.poll(cpu_s + 5):  # wall clock: a child blocked on nothing still ends
            msg = f"{filename}: took longer than {cpu_s} s to read"
            raise UnreadableDocument(msg)
        kind, payload = receiver.recv()
    except EOFError:  # killed by a limit before it could answer
        msg = f"{filename}: stopped by its memory or time limit while being read"
        raise UnreadableDocument(msg) from None
    finally:
        receiver.close()
        if child.is_alive():
            child.kill()
        child.join(5)
    match kind:
        case "ok":
            return payload
        case "unreadable":
            raise UnreadableDocument(payload)
        case "memory":
            msg = f"{filename}: needs more than {memory_bytes:,} bytes of memory to read"
            raise UnreadableDocument(msg)
        case _:
            msg = f"{filename}: the reader failed ({payload})"
            raise RuntimeError(msg)
