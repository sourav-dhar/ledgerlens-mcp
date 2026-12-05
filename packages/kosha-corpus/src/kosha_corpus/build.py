"""Render every catalogued version from its source into ``<out>/<department>/``."""

from pathlib import Path
from typing import Any

import yaml

from kosha_corpus import render
from kosha_corpus.catalogue import Entry, Version, load_catalogue
from kosha_corpus.sources import FrontMatter, front_matter, read_source
from kosha_domain.vocabulary import Department, SourceFormat

SUFFIX = {
    SourceFormat.MD: "md",
    SourceFormat.HTML: "html",
    SourceFormat.PDF: "pdf",
    SourceFormat.DOCX: "docx",
    SourceFormat.OPENAPI: "yaml",
}


def _rendered(entry: Entry, version: Version, folder: Path) -> bytes:
    name = f"{entry.doc_code}@{version.version}"
    if entry.source_format is SourceFormat.OPENAPI:
        document: dict[str, Any] = yaml.safe_load((folder / f"{name}.yaml").read_text("utf-8"))
        front = front_matter(document["info"].get("x-kosha-document", {}), Path(f"{name}.yaml"))
        _check_history(name, version, front)
        return render.openapi(entry, version, document, front)
    source = read_source(folder / f"{name}.md")
    _check_history(name, version, source.front)
    match entry.source_format:
        case SourceFormat.MD:
            return render.markdown(entry, version, source).encode()
        case SourceFormat.HTML:
            return render.html(entry, version, source)
        case SourceFormat.DOCX:
            return render.docx(entry, version, source)
        case SourceFormat.PDF:
            return render.pdf(entry, version, source)


def _check_history(name: str, version: Version, front: FrontMatter) -> None:
    history = front.revision_history
    if history and (history[0].version, history[0].date) != (
        version.version,
        version.effective_date,
    ):
        msg = (
            f"{name}: revision history opens with {history[0].version} on {history[0].date}, "
            f"not {version.version} on {version.effective_date}"
        )
        raise ValueError(msg)


def build_corpus(*, catalogue: Path, sources: Path, out: Path) -> None:
    """Render every version into ``out``, replacing any rendering a previous build left there.

    Only files the build itself names (``<department>/<doc_code>@<version>.<suffix>``) are
    removed, so pointing ``out`` at the wrong folder cannot delete anything else."""
    for department in Department:
        for stale in (out / department).glob("*@*.*"):
            if stale.suffix.removeprefix(".") in SUFFIX.values():
                stale.unlink()
    for entry in load_catalogue(catalogue):
        for version in entry.versions:
            data = _rendered(entry, version, sources / entry.department)
            target = out / entry.department / f"{entry.doc_code}@{version.version}"
            target = target.with_name(f"{target.name}.{SUFFIX[entry.source_format]}")
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
