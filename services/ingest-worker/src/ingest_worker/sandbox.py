"""Read an untrusted file in a child process that has a memory and a CPU limit.

A parser is a large surface: pdfminer applies whatever filter chain a PDF names (Flate twice
over, LZW, RunLength), zipfile inflates whatever a DOCX member claims, and each can be made to
allocate gigabytes or loop from a file of a few hundred bytes. Checking every encoding in
advance is a game of catch-up, so the worker does not try: it parses in a child whose address
space and CPU time are capped, and a child stopped by either limit is a refusal, a permanent
failure, while the worker carries on with the rest of the batch.

The limits contain resource use. They are not privilege separation: the child has the
worker's environment, so a memory-corruption bug in a native parser would have the worker's
access either way.

``RLIMIT_AS`` is enforced by Linux (Lambda, the container image, CI); macOS ignores it, so a
developer's Mac gets the CPU limit only. Children start from a fork server that has already
imported the parsers, so each file costs a fork, not an interpreter start.
"""

import contextlib
import multiprocessing
import pickle
import resource
import signal
import sys
from collections.abc import Callable
from dataclasses import dataclass
from multiprocessing.connection import Connection
from typing import Any

from ingest_worker.prepare import PreparedDocument, UnreadableDocument, prepare

MEMORY_BYTES = 1536 * 1024 * 1024
"""Address space for one parse. A child starts at about 40 MB with every parser loaded, and
the largest corpus file needs a few megabytes more."""
CPU_S = 20
"""CPU time for one parse; the largest corpus PDF takes 0.2 s, a 300-page PDF about 10 s."""
GRACE_S = 5
"""Wall-clock time beyond ``CPU_S`` before a child that is not computing is given up on."""
MAX_RESULT_BYTES = 64 * 1024 * 1024
"""The largest answer a child may send back (``prepare`` bounds the text well below this)."""

_PRELOAD = ["__main__", "ingest_worker.prepare", "pdfplumber", "docx", "selectolax.lexbor", "yaml"]
"""Imported once by the fork server, so a child starts with them. ``__main__`` too: under the
image's console script a child would otherwise import the worker's entry point (boto3,
psycopg) again for every file."""
_REFUSING_SIGNALS = {signal.SIGXCPU, signal.SIGKILL, signal.SIGSEGV, signal.SIGBUS}
"""How a limit or a crashing parser ends a child: the file's doing, so a refusal."""

type Work = Callable[[bytes, str], PreparedDocument]


class ReadDeadline(RuntimeError):  # noqa: N818 (named for what ran out)
    """The read was cut short by the caller's deadline, not by the file: try again later."""


def _context() -> Any:
    if sys.platform == "linux":
        context = multiprocessing.get_context("forkserver")
        context.set_forkserver_preload(_PRELOAD)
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
    limits = (
        (resource.RLIMIT_AS, (job.memory_bytes, job.memory_bytes)),
        # SIGXCPU at the soft limit; the hard limit, a second later, is SIGKILL's backstop.
        (resource.RLIMIT_CPU, (job.cpu_s, job.cpu_s + 1)),
        (resource.RLIMIT_CORE, (0, 0)),  # SIGXCPU would otherwise dump core
    )
    for limit, values in limits:
        # macOS refuses RLIMIT_AS; its CPU limit and the parent's timer still apply.
        with contextlib.suppress(ValueError, OSError):
            resource.setrlimit(limit, values)
    try:
        answer: tuple[str, object] = ("ok", job.work(job.data, job.filename))
    except UnreadableDocument as exc:
        answer = ("unreadable", str(exc))
    except MemoryError:
        answer = ("memory", "")
    except Exception as exc:  # a parser bug this file triggers: the file's, so permanent
        answer = ("unreadable", f"{job.filename}: cannot be read ({type(exc).__name__})")
    try:
        message = pickle.dumps(answer)
    except MemoryError:
        message = pickle.dumps(("memory", ""))
    if len(message) > MAX_RESULT_BYTES:
        message = pickle.dumps(("unreadable", f"{job.filename}: too much text once read"))
    reply.send_bytes(message)


def _ended(child: Any, filename: str) -> Exception:
    """Why a child closed the pipe without answering: a refusal if a limit or a crash ended
    it, a transient error if it never got to the file (it could not start or set up)."""
    child.join(5)
    code = child.exitcode
    if code is not None and code < 0 and -code in _REFUSING_SIGNALS:
        name = signal.Signals(-code).name
        msg = f"{filename}: stopped by signal {name} while being read (a limit, or a crash)"
        return UnreadableDocument(msg)
    msg = f"{filename}: the reader exited ({code}) before answering"
    return RuntimeError(msg)


def prepare_isolated(
    data: bytes,
    filename: str,
    wall_s: float | None = None,
    *,
    memory_bytes: int = MEMORY_BYTES,
    cpu_s: int = CPU_S,
    _work: Work = prepare,
) -> PreparedDocument:
    """``prepare(data, filename)``, run in a limited child process.

    Raises ``UnreadableDocument`` when the file is not a document, needs more memory or time
    than allowed, or crashes its parser; ``ReadDeadline`` when ``wall_s`` (the time the
    caller has left) runs out first; ``RuntimeError`` when the child failed for a reason that
    is not the file's. The last two are transient."""
    limit_s = cpu_s + GRACE_S
    deadline_cut = wall_s is not None and wall_s < limit_s
    wait_s = max(0.0, wall_s) if wall_s is not None and deadline_cut else float(limit_s)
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
        if not receiver.poll(wait_s):
            if deadline_cut:
                msg = f"{filename}: not read within the {wait_s:.1f} s the invocation had left"
                raise ReadDeadline(msg)
            msg = f"{filename}: took longer than {limit_s} s to read"
            raise UnreadableDocument(msg)
        message = receiver.recv_bytes(MAX_RESULT_BYTES)
    except (EOFError, OSError):  # closed without an answer, or one cut off mid-send
        raise _ended(child, filename) from None
    finally:
        receiver.close()
        if child.is_alive():
            child.kill()
        child.join(5)
    # Our own child's answer: our dataclasses carrying strings it parsed (see the module).
    kind, payload = pickle.loads(message)  # noqa: S301
    match kind:
        case "ok":
            return payload
        case "unreadable":
            raise UnreadableDocument(payload)
        case _:
            msg = f"{filename}: needs more than {memory_bytes:,} bytes of memory to read"
            raise UnreadableDocument(msg)
