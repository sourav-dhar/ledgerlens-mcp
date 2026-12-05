"""Every passage of the committed corpus, and every golden question, has a recorded vector.

A corpus edit changes some passages' text, and with it their keys; until the recordings are
refreshed (``uv run poe embeddings-record``), the simulator would answer those passages with
stand-in vectors and retrieval quality would silently drop. This test makes that visible.
"""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parents[3]


def test_the_recordings_cover_every_passage_and_question() -> None:
    checked = subprocess.run(  # noqa: S603 (our own script, by path)
        [sys.executable, str(ROOT / "scripts" / "record_embeddings.py"), "--check"],
        capture_output=True,
        text=True,
        check=False,
        cwd=ROOT,
    )

    assert checked.returncode == 0, f"{checked.stdout}run `uv run poe embeddings-record`"
    assert checked.stdout.endswith(", 0 to record\n")
