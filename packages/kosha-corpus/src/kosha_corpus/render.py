"""One renderer per source format. Each is a pure function of its input: no clocks, no
randomness, no file-system state, so the same source always gives the same bytes."""

import io
import zipfile
from datetime import UTC, datetime
from functools import cache
from html import escape
from pathlib import Path
from typing import Any

import yaml
from docx import Document
from docx.document import Document as DocxDocument
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Flowable,
    ListFlowable,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    TableStyle,
)
from reportlab.platypus import Paragraph as PdfParagraph
from reportlab.platypus import Table as PdfTable

from kosha_corpus.blocks import MARKDOWN, Code, Heading, Items, Paragraph, Quote, Table, blocks
from kosha_corpus.catalogue import Entry, Version
from kosha_corpus.control import DISCLAIMER, control_rows
from kosha_corpus.sources import FrontMatter, Source

# Every zip member and the DOCX core properties carry this instead of the build time.
_EPOCH = datetime(2021, 1, 1, tzinfo=UTC)


def markdown(entry: Entry, version: Version, source: Source) -> str:
    lines = [f"# {entry.title}", "", "| Document control | |", "|---|---|"]
    lines += [f"| {name} | {value} |" for name, value in control_rows(entry, version, source.front)]
    # The notice sits between the control block and the first section, so it is never part of
    # a chunk: it would otherwise match every query about Kosha.
    lines += ["", f"> {DISCLAIMER}"]
    if source.front.revision_history:
        lines += ["", "## Revision history", "", "| Version | Date | Summary |", "|---|---|---|"]
        lines += [
            f"| {r.version} | {r.date.isoformat()} | {r.summary} |"
            for r in source.front.revision_history
        ]
    lines += ["", source.body, ""]
    return "\n".join(lines)


def html(entry: Entry, version: Version, source: Source) -> bytes:
    body = MARKDOWN.render(markdown(entry, version, source))
    page = (
        "<!doctype html>\n"
        '<html lang="en-IN">\n<head>\n<meta charset="utf-8">\n'
        f"<title>{escape(entry.title)}</title>\n"
        f'<meta name="kosha:doc_code" content="{escape(entry.doc_code)}">\n'
        "</head>\n<body>\n<main>\n"
        f"{body}"
        "</main>\n</body>\n</html>\n"
    )
    return page.encode()


def docx(entry: Entry, version: Version, source: Source) -> bytes:
    document = Document()
    props = document.core_properties
    props.title = entry.title
    props.identifier = f"{entry.doc_code}@{version.version}"
    props.author = props.last_modified_by = "Kosha Financial"
    props.created = props.modified = _EPOCH.replace(tzinfo=None)
    props.revision = 1
    for block in blocks(markdown(entry, version, source)):
        match block:
            case Heading(level=level, text=text):
                document.add_heading(text, level=min(level - 1, 9))
            case Paragraph(text=text):
                document.add_paragraph(text)
            case Quote(text=text):
                document.add_paragraph(text, style="Intense Quote")
            case Code(text=text):
                document.add_paragraph(text, style="No Spacing")
            case Items(ordered=ordered, items=items):
                style = "List Number" if ordered else "List Bullet"
                for item in items:
                    document.add_paragraph(item, style=style)
            case Table(header=header, rows=rows):
                table = document.add_table(rows=1 + len(rows), cols=len(header), style="Table Grid")
                for r, cells in enumerate((header, *rows)):
                    for c, text in enumerate(cells):
                        table.cell(r, c).text = text
    _slim(document)
    raw = io.BytesIO()
    document.save(raw)
    return _fixed_zip(raw.getvalue())


_W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def _slim(document: DocxDocument) -> None:
    """Drop what python-docx's template carries and the document does not use: about 800 KB
    of style definitions, an effects copy of them and a thumbnail. The archive is stored
    uncompressed (see ``_fixed_zip``), so its size is the size of its parts."""
    # python-docx's XML elements are lxml elements, which ship without type information.
    styles: Any = document.styles.element
    by_id: dict[str | None, Any] = {s.get(f"{_W}styleId"): s for s in styles.iterfind(f"{_W}style")}
    used = {p.style.style_id for p in document.paragraphs if p.style is not None}
    used |= {t.style.style_id for t in document.tables if t.style is not None}
    used |= {i for i, s in by_id.items() if s.get(f"{_W}default") == "1"}
    keep: set[str | None] = set()
    pending = list(used)
    while pending:
        style_id = pending.pop()
        if style_id in keep or style_id not in by_id:
            continue
        keep.add(style_id)
        for ref in ("basedOn", "link", "next"):
            linked: Any = by_id[style_id].find(f"{_W}{ref}")
            if linked is not None:
                pending.append(linked.get(f"{_W}val"))
    for style_id, style in by_id.items():
        if style_id not in keep:
            styles.remove(style)
    latent: Any = styles.find(f"{_W}latentStyles")
    if latent is not None:
        styles.remove(latent)
    package = document.part.package
    if package is None:  # pragma: no cover - a document python-docx created has its package
        msg = "a document without its package"
        raise ValueError(msg)
    for rels in (document.part.rels, package.rels):
        for rel_id, rel in list(rels.items()):
            if rel.reltype.rsplit("/", 1)[-1] in ("stylesWithEffects", "thumbnail"):
                del rels[rel_id]


def _fixed_zip(data: bytes) -> bytes:
    """The same archive with every member stamped ``_EPOCH`` and stored uncompressed, so a
    rebuild is byte-identical on any machine: deflate output differs between zlib builds."""
    out = io.BytesIO()
    stamp = _EPOCH.timetuple()[:6]
    with (
        zipfile.ZipFile(io.BytesIO(data)) as source,
        zipfile.ZipFile(out, "w", zipfile.ZIP_STORED) as target,
    ):
        for info in source.infolist():
            fixed = zipfile.ZipInfo(info.filename, date_time=stamp)
            fixed.compress_type = zipfile.ZIP_STORED
            fixed.external_attr = 0o600 << 16
            fixed.create_system = 3  # as on Unix, whichever machine builds it
            target.writestr(fixed, source.read(info.filename))
    return out.getvalue()


def openapi(entry: Entry, version: Version, document: dict[str, Any], front: FrontMatter) -> bytes:
    """The source OpenAPI document, with the catalogue's document control and the source's
    per-version fields (``front``, already validated) in ``info.x-kosha-document``, and the
    disclaimer appended to ``info.description``."""
    info: dict[str, Any] = document["info"]
    info["x-kosha-document"] = {
        "title": entry.title,
        "doc_code": entry.doc_code,
        "version": version.version,
        "status": version.status.value,
        "effective_date": version.effective_date,
        "department": entry.department.value,
        "doc_type": entry.doc_type.value,
        "owner_role": entry.owner_role,
        "approver": entry.approver,
        "classification": entry.classification.value,
        **front.model_dump(exclude={"doc_code", "version"}, exclude_defaults=True),
    }
    description = str(info.get("description", "")).strip()
    info["description"] = f"{description}\n\n{DISCLAIMER}".strip()
    # types-pyyaml leaves one overload parameter unknown; the call itself is fully typed here.
    dumped: str = yaml.safe_dump(  # pyright: ignore[reportUnknownMemberType]
        document, sort_keys=False, allow_unicode=True, width=100
    )
    return dumped.encode()


_FONTS = Path(__file__).parent / "fonts"


@cache
def _font_glyphs() -> frozenset[int]:
    """Register the bundled DejaVu subsets once; the code points they can draw."""
    faces = {"Kosha": "DejaVuSans", "Kosha-Bold": "DejaVuSans-Bold", "Kosha-Mono": "DejaVuSansMono"}
    for name, file in faces.items():
        # types-reportlab leaves registerFont's parameter unannotated.
        pdfmetrics.registerFont(  # pyright: ignore[reportUnknownMemberType]
            TTFont(name, _FONTS / f"{file}.ttf")
        )
    regular = TTFont("Kosha-Probe", _FONTS / "DejaVuSans.ttf")
    return frozenset(regular.face.charToGlyph)


def _styles() -> dict[str, ParagraphStyle]:
    body = ParagraphStyle("body", fontName="Kosha", fontSize=9.5, leading=13, spaceAfter=5)
    return {
        "body": body,
        "cell": ParagraphStyle("cell", parent=body, fontSize=8.5, leading=11, spaceAfter=0),
        "quote": ParagraphStyle("quote", parent=body, leftIndent=8 * mm, textColor=colors.dimgrey),
        "code": ParagraphStyle("code", parent=body, fontName="Kosha-Mono", fontSize=8, leading=10),
        **{
            f"h{level}": ParagraphStyle(
                f"h{level}",
                parent=body,
                fontName="Kosha-Bold",
                fontSize=size,
                leading=size + 4,
                spaceBefore=8,
                spaceAfter=4,
            )
            for level, size in ((1, 16), (2, 13), (3, 11), (4, 10))
        },
    }


def _text(text: str) -> str:
    return escape(text, quote=False).replace("\n", "<br/>")


def pdf(entry: Entry, version: Version, source: Source) -> bytes:
    """A4 pages laid out by reportlab in invariant mode: no creation date, no random IDs."""
    text = markdown(entry, version, source)
    glyphs = _font_glyphs()
    if missing := sorted({c for c in text if ord(c) not in glyphs and c not in "\n\t"}):
        msg = f"{entry.doc_code}@{version.version}: the PDF font cannot draw {''.join(missing)!r}"
        raise ValueError(msg)
    styles = _styles()
    story: list[Flowable] = []
    for block in blocks(text):
        match block:
            case Heading(level=level, text=heading):
                story.append(PdfParagraph(_text(heading), styles[f"h{min(level, 4)}"]))
            case Paragraph(text=paragraph):
                story.append(PdfParagraph(_text(paragraph), styles["body"]))
            case Quote(text=quote):
                story.append(PdfParagraph(_text(quote), styles["quote"]))
            case Code(text=code):
                story.append(Preformatted(code, styles["code"]))
            case Items(ordered=ordered, items=items):
                story.append(
                    ListFlowable(
                        [PdfParagraph(_text(item), styles["body"]) for item in items],
                        bulletType="1" if ordered else "bullet",
                        bulletFontName="Kosha",
                        bulletFontSize=8,
                    )
                )
            case Table(header=header, rows=rows):
                cells = [
                    [PdfParagraph(_text(c), styles["cell"]) for c in row] for row in (header, *rows)
                ]
                grid = TableStyle(
                    [
                        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
                        ("BACKGROUND", (0, 0), (-1, 0), colors.whitesmoke),
                        ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ]
                )
                table = PdfTable(cells, repeatRows=1, hAlign="LEFT", style=grid)
                story += [table, Spacer(1, 4 * mm)]
    out = io.BytesIO()
    document = SimpleDocTemplate(
        out,
        pagesize=A4,
        title=entry.title,
        author="Kosha Financial",
        subject=f"{entry.doc_code}@{version.version}",
        creator="kosha-corpus",
        invariant=1,
        # Uncompressed streams: deflate output differs between zlib builds, and the corpus
        # must rebuild to the same bytes on a laptop and in CI.
        pageCompression=0,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
    )
    document.build(story)
    return out.getvalue()
