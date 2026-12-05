"""Untrusted files are read in a child process with a memory and CPU limit.

Whatever a parser does with a crafted file (a PDF filter chain that inflates to gigabytes,
a DOCX member in a format that inflates without bound, a quadratic loop), it happens in the
child: the worker sees a refusal, not an out-of-memory crash. The address-space limit is
enforced by Linux (Lambda, the image, CI); macOS ignores it, so those tests run there only.
"""

import sys
import time
import zlib

import pytest
from corpus_files import corpus_file
from sandbox_work import crash, exit_early, grow, index_error, spin

from ingest_worker.prepare import UnreadableDocument
from ingest_worker.sandbox import ReadDeadline, prepare_isolated

LINUX_ONLY = pytest.mark.skipif(
    sys.platform != "linux", reason="RLIMIT_AS is enforced by Linux, not macOS"
)


def test_a_good_file_comes_back_prepared() -> None:
    prepared = prepare_isolated(corpus_file("CMP-SOP-981", "lucuma"), "CMP-SOP-981@1.0.md")

    assert prepared.document.doc_code == "CMP-SOP-981"
    assert any("lucuma" in c.content for c in prepared.chunks)


def test_a_file_that_is_not_a_document_is_refused_for_good() -> None:
    with pytest.raises(UnreadableDocument, match="document-control"):
        prepare_isolated(b"## 1 No control block\n", "CMP-SOP-981@1.0.md")


def test_a_parse_that_runs_past_its_time_is_refused() -> None:
    with pytest.raises(UnreadableDocument, match=r"SIGXCPU|longer than"):
        prepare_isolated(b"spin", "x.md", cpu_s=1, _work=spin)


@LINUX_ONLY
def test_a_parse_that_needs_more_memory_than_allowed_is_refused() -> None:
    # The child's own MemoryError, not a kernel OOM kill: only the address-space limit
    # produces this message.
    with pytest.raises(UnreadableDocument, match="needs more than"):
        prepare_isolated(b"grow", "x.md", memory_bytes=256 * 1024 * 1024, _work=grow)


@LINUX_ONLY
def test_a_pdf_whose_filters_inflate_to_gigabytes_is_refused() -> None:
    # Two Flate filters in a chain: a few hundred bytes that pdfminer inflates twice over.
    inner = zlib.compress(b"\0" * (1024 * 1024 * 1024), 9)
    content = zlib.compress(inner, 9)
    data = b"".join(
        [
            b"%PDF-1.4\n1 0 obj <</Type/Catalog/Pages 2 0 R>> endobj\n",
            b"2 0 obj <</Type/Pages/Kids[3 0 R]/Count 1>> endobj\n",
            b"3 0 obj <</Type/Page/Parent 2 0 R/MediaBox[0 0 612 792]/Contents 4 0 R>> endobj\n",
            f"4 0 obj <</Length {len(content)}/Filter[/FlateDecode/FlateDecode]>>".encode(),
            b" stream\n",
            content,
            b"\nendstream endobj\ntrailer <</Root 1 0 R>>\n%%EOF\n",
        ]
    )

    started = time.monotonic()

    # Capped, pdfminer runs out of memory mid-inflate; pdfplumber reports that as its own
    # exception. Uncapped, the bomb would inflate until the CPU limit, 20 s later.
    with pytest.raises(UnreadableDocument, match=r"PdfminerException|needs more than"):
        prepare_isolated(data, "CMP-SOP-981@1.0.pdf", memory_bytes=512 * 1024 * 1024)
    assert time.monotonic() - started < 10


def test_a_parser_bug_a_file_triggers_is_a_refusal_of_that_file() -> None:
    with pytest.raises(UnreadableDocument, match="IndexError"):
        prepare_isolated(b"x", "x.md", _work=index_error)


def test_a_reader_killed_by_a_signal_is_a_refusal() -> None:
    with pytest.raises(UnreadableDocument, match="signal"):
        prepare_isolated(b"x", "x.md", _work=crash)


def test_a_reader_that_exits_before_reading_is_not_the_file_s_fault() -> None:
    with pytest.raises(RuntimeError, match="exited"):
        prepare_isolated(b"x", "x.md", _work=exit_early)


def test_a_read_cut_short_by_the_invocation_s_deadline_is_tried_again_later() -> None:
    with pytest.raises(ReadDeadline):
        prepare_isolated(b"spin", "x.md", 1.0, _work=spin)
