"""``python -m kosha_corpus``: render the knowledge-base corpus from its sources.

``uv run poe corpus-build`` writes ``corpus/`` at the repository root, which is committed;
CI rebuilds it and fails if the committed files differ.
"""

import argparse
from collections.abc import Sequence
from pathlib import Path

from kosha_corpus.build import build_corpus

PACKAGE = Path(__file__).parent


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="kosha-corpus", description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("corpus"), help="where to write")
    args = parser.parse_args(argv)
    build_corpus(catalogue=PACKAGE / "catalogue.toml", sources=PACKAGE / "sources", out=args.out)


if __name__ == "__main__":
    main()
