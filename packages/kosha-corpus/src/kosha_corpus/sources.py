"""A source file: YAML front matter for what changes per version, then the Markdown body."""

from datetime import date
from pathlib import Path

import yaml
from pydantic import BaseModel, ConfigDict, ValidationError


class _Frozen(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class Revision(_Frozen):
    version: str
    date: date
    summary: str


class FrontMatter(_Frozen):
    doc_code: str
    version: str
    review_due: date | None = None
    regulatory_refs: tuple[str, ...] = ()
    tags: tuple[str, ...] = ()
    revision_history: tuple[Revision, ...] = ()


class Source(_Frozen):
    front: FrontMatter
    body: str


_FENCE = "---\n"


def read_source(path: Path) -> Source:
    """The source at ``path``, which must be filed under its own ``<doc_code>@<version>``."""
    text = path.read_text(encoding="utf-8")
    if not text.startswith(_FENCE):
        msg = f"{path.name}: no front matter"
        raise ValueError(msg)
    raw, _, body = text.removeprefix(_FENCE).partition(f"\n{_FENCE}")
    return Source(front=front_matter(yaml.safe_load(raw), path), body=body.strip("\n"))


def front_matter(raw: object, path: Path) -> FrontMatter:
    """``raw`` validated as the front matter of the source at ``path``, which must be filed
    under its own ``<doc_code>@<version>``."""
    try:
        front = FrontMatter.model_validate(raw)
    except ValidationError as exc:
        fields = ", ".join(".".join(map(str, e["loc"])) for e in exc.errors())
        msg = f"{path.name}: invalid front matter ({fields})"
        raise ValueError(msg) from exc
    if f"{front.doc_code}@{front.version}" != path.stem:
        msg = f"{path.name}: front matter says {front.doc_code}@{front.version}"
        raise ValueError(msg)
    return front
