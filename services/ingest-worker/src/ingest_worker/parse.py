"""Each source format read into the same flat list of blocks: headings, text and tables.

Everything downstream (the document record, chunking) works on blocks, so a new format needs
only a reader here.
"""

import re
from dataclasses import dataclass

from markdown_it import MarkdownIt
from markdown_it.token import Token


@dataclass(frozen=True)
class Heading:
    level: int
    text: str


@dataclass(frozen=True)
class Text:
    text: str


@dataclass(frozen=True)
class Table:
    rows: tuple[tuple[str, ...], ...]
    """Header row first."""


type Block = Heading | Text | Table

_MARKDOWN = MarkdownIt("commonmark").enable("table")


def _inline(token: Token) -> str:
    return "".join(
        "\n" if child.type in ("softbreak", "hardbreak") else child.content
        for child in token.children or ()
    ).strip()


def markdown_blocks(text: str) -> list[Block]:
    tokens = _MARKDOWN.parse(text)
    out: list[Block] = []
    table: list[tuple[str, ...]] | None = None
    row: list[str] = []
    list_depth = 0
    for i, token in enumerate(tokens):
        match token.type:
            case "heading_open":
                out.append(Heading(int(token.tag[1]), _inline(tokens[i + 1])))
            case "table_open":
                table = []
            case "tr_open":
                row = []
            case "tr_close" if table is not None:
                table.append(tuple(row))
            case "table_close" if table is not None:
                out.append(Table(tuple(table)))
                table = None
            case "bullet_list_open" | "ordered_list_open":
                list_depth += 1
            case "bullet_list_close" | "ordered_list_close":
                list_depth -= 1
            case "inline" if table is not None:
                row.append(_inline(token))
            case "inline" if tokens[i - 1].type == "paragraph_open":
                text = _inline(token)
                out.append(Text(f"- {text}" if list_depth else text))
            case "fence" | "code_block":
                out.append(Text(token.content.rstrip("\n")))
            case _:
                pass
    return out


_HEADINGS = {"h1": 1, "h2": 2, "h3": 3, "h4": 4, "h5": 5, "h6": 6}


def _squeeze(text: str) -> str:
    return " ".join(text.split())


def html_blocks(text: str) -> list[Block]:
    """Headings, paragraphs, list items, preformatted text and tables of the page's ``main``
    (or ``body``), in document order."""
    from selectolax.lexbor import LexborHTMLParser  # noqa: PLC0415 (only HTML needs it)

    text = re.sub(r"<br\s*/?>", " ", text, flags=re.IGNORECASE)  # a break separates words
    page = LexborHTMLParser(text)
    root = page.css_first("main") or page.body
    out: list[Block] = []
    if root is None:
        return out
    for node in root.traverse(include_text=False):
        tag = node.tag
        if tag in _HEADINGS:
            out.append(Heading(_HEADINGS[tag], _squeeze(node.text())))
        elif tag == "p" and (node.parent is None or node.parent.tag not in ("li", "td", "th")):
            out.append(Text(_squeeze(node.text())))
        elif tag == "li":
            # Only the item's own text: a nested list's items are visited in their turn.
            own = "".join(
                child.text()
                for child in node.iter(include_text=True)
                if child.tag not in ("ul", "ol")
            )
            out.append(Text(f"- {_squeeze(own)}"))
        elif tag == "pre":
            out.append(Text(node.text(strip=False).rstrip("\n")))
        elif tag == "table":
            rows = tuple(
                tuple(_squeeze(cell.text()) for cell in tr.css("th, td")) for tr in node.css("tr")
            )
            out.append(Table(rows))
    return out


class LimitExceeded(ValueError):  # noqa: N818 (a refusal, named for what was refused)
    """A file over one of ingestion's size limits. Its message names only sizes, never the
    file's content, so it is safe to log."""


MAX_UNPACKED_BYTES = 50 * 1024 * 1024
"""What a DOCX may unpack to. python-docx reads each part whole, so a small archive of
compressed zeros (a zip bomb) would otherwise take the worker's memory."""
MAX_PDF_PAGES = 300
"""The longest corpus PDF has a few dozen pages; pdfminer decompresses every one."""


_CHUNK = 1024 * 1024


def _check_unpacked(data: bytes) -> None:
    """Inflate every member of a DOCX a megabyte at a time and count what comes out, before
    python-docx reads any part whole. The sizes a zip declares can lie: a member that claims
    4 KB can inflate to gigabytes, and a bounded read stops at what it was asked for (and at
    the declared size, which a lying member then fails its CRC against)."""
    import io  # noqa: PLC0415
    import zipfile  # noqa: PLC0415

    total = 0
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        for info in archive.infolist():
            with archive.open(info) as member:
                while chunk := member.read(_CHUNK):
                    total += len(chunk)
                    if total > MAX_UNPACKED_BYTES:
                        msg = f"unpacks to more than {MAX_UNPACKED_BYTES:,} bytes"
                        raise LimitExceeded(msg)


_STREAM = re.compile(rb"(?<!end)stream\r?\n")


def _check_streams(data: bytes) -> None:
    """Inflate every compressed stream of a PDF a megabyte at a time and count what comes
    out, before pdfminer inflates any of them whole: a one-page PDF of a few hundred
    kilobytes can carry a content stream that inflates to gigabytes. A stream that is not
    zlib-compressed is not counted; pdfminer reads those as they are."""
    import zlib  # noqa: PLC0415

    total = 0
    for found in _STREAM.finditer(data):
        end = data.find(b"endstream", found.end())
        if end < 0:
            break
        inflater = zlib.decompressobj()
        pending = data[found.end() : end]
        try:
            while pending and total <= MAX_UNPACKED_BYTES:
                total += len(inflater.decompress(pending, _CHUNK))
                pending = inflater.unconsumed_tail
        except zlib.error:
            continue
        if total > MAX_UNPACKED_BYTES:
            msg = f"its streams inflate to more than {MAX_UNPACKED_BYTES:,} bytes"
            raise LimitExceeded(msg)


def docx_blocks(data: bytes) -> list[Block]:
    """Paragraphs and tables in body order. ``Title`` is the level-1 heading and ``Heading n``
    is level n + 1, as the generator writes them; list styles become ``- `` items."""
    import io  # noqa: PLC0415

    from docx import Document  # noqa: PLC0415 (only DOCX needs it)
    from docx.table import Table as DocxTable  # noqa: PLC0415

    _check_unpacked(data)
    out: list[Block] = []
    for item in Document(io.BytesIO(data)).iter_inner_content():
        if isinstance(item, DocxTable):
            out.append(Table(tuple(tuple(c.text for c in row.cells) for row in item.rows)))
            continue
        style = item.style.name if item.style is not None and item.style.name else ""
        if style == "Title":
            out.append(Heading(1, item.text))
        elif style.startswith("Heading ") and style.removeprefix("Heading ").isdigit():
            out.append(Heading(int(style.removeprefix("Heading ")) + 1, item.text))
        elif style.startswith("List"):
            out.append(Text(f"- {item.text}"))
        elif item.text.strip():
            out.append(Text(item.text))
    return out


@dataclass(frozen=True)
class _Line:
    page: int
    top: float
    bottom: float
    text: str
    size: float
    bold: bool
    mono: bool
    marker: bool
    """The line opens with a list marker (a bullet or a number) set apart from its text."""


_PARAGRAPH_GAP = 6.0
"""Points between lines that start a new paragraph: the generator's body leading leaves about
3.5 between lines of one paragraph and 8.5 between paragraphs."""


_SAME_LINE = 3.0
"""Points between the tops of words on one line: a list marker is set smaller than its text."""
_MARKER_GAP = 4.0
"""Points between a list marker and its text; words in running text sit about 2.6 apart."""


def _level(size: float) -> int:
    """The generator's heading sizes (16, 13, 11, 10 pt) back to levels 1 to 4."""
    return 1 if size >= 15 else 2 if size >= 12.5 else 3 if size >= 10.75 else 4  # noqa: PLR2004


def pdf_blocks(data: bytes) -> list[Block]:
    """Lines read with their font: bold lines are headings (level from their size), mono lines
    are code, the rest are paragraphs split on vertical gaps; ruled tables come from their grid.
    A paragraph or a table that runs onto the next page is joined back together."""
    import io  # noqa: PLC0415

    import pdfplumber  # noqa: PLC0415 (only PDF needs it)

    items: list[tuple[int, float, _Line | Table]] = []
    _check_streams(data)
    with pdfplumber.open(io.BytesIO(data)) as pdf:
        if len(pdf.pages) > MAX_PDF_PAGES:
            msg = f"{len(pdf.pages)} pages, more than {MAX_PDF_PAGES}"
            raise LimitExceeded(msg)
        for number, page in enumerate(pdf.pages):
            tables = page.find_tables()
            for table in tables:
                rows = tuple(
                    tuple(" ".join((cell or "").split()) for cell in row) for row in table.extract()
                )
                items.append((number, table.bbox[1], Table(rows)))
            words = [
                w
                for w in page.extract_words(extra_attrs=["fontname", "size"])
                if not any(
                    x0 <= w["x0"] <= x1 and top <= w["top"] <= bottom
                    for x0, top, x1, bottom in (t.bbox for t in tables)
                )
            ]
            lines: dict[float, list[dict[str, object]]] = {}
            for word in sorted(words, key=lambda w: float(w["top"])):
                top = float(word["top"])
                near = next((t for t in lines if abs(t - top) <= _SAME_LINE), None)
                lines.setdefault(top if near is None else near, []).append(word)
            for top, line in sorted(lines.items()):
                line.sort(key=lambda w: float(str(w["x0"])))
                fonts = [str(w["fontname"]) for w in line]
                first = str(line[0]["text"])
                marker = (
                    len(line) > 1
                    and not all(f.endswith("-Bold") for f in fonts)
                    and (first == "\u2022" or first.rstrip(".").isdigit())
                    and float(str(line[1]["x0"])) - float(str(line[0]["x1"])) > _MARKER_GAP
                )
                items.append(
                    (
                        number,
                        top,
                        _Line(
                            page=number,
                            top=top,
                            bottom=max(float(str(w["bottom"])) for w in line),
                            text=" ".join(str(w["text"]) for w in line[1:] if marker)
                            or " ".join(str(w["text"]) for w in line),
                            size=max(float(str(w["size"])) for w in line),
                            bold=all(f.endswith("-Bold") for f in fonts),
                            mono=all(f.endswith("Mono") for f in fonts),
                            marker=marker,
                        ),
                    )
                )
    return _assemble([item for _, _, item in sorted(items, key=lambda i: (i[0], i[1]))])


def _heading(out: list[Block], item: _Line, previous: _Line | None, gap: float) -> None:
    """A bold line: a new heading, or the next line of one that wrapped (same size, close)."""
    last = out[-1] if out else None
    wrapped = (
        isinstance(last, Heading)
        and previous is not None
        and previous.bold
        and previous.size == item.size
        and gap < item.size
    )
    if isinstance(last, Heading) and wrapped:
        out[-1] = Heading(last.level, f"{last.text} {item.text}")
    else:
        out.append(Heading(_level(item.size), item.text))


def _text(out: list[Block], item: _Line, previous: _Line | None, gap: float) -> None:
    """A plain line: a list item, the next line of a code block or paragraph, or a new one."""
    last = out[-1] if out else None
    if item.mono:
        if isinstance(last, Text) and previous is not None and previous.mono:
            out[-1] = Text(f"{last.text}\n{item.text}")
        else:
            out.append(Text(item.text))
    elif item.marker:
        out.append(Text(f"- {item.text}"))
    elif (
        isinstance(last, Text)
        and previous is not None
        and not previous.bold
        and not previous.mono
        and gap < _PARAGRAPH_GAP
    ):
        out[-1] = Text(f"{last.text} {item.text}")
    else:
        out.append(Text(item.text))


def _assemble(items: list["_Line | Table"]) -> list[Block]:
    out: list[Block] = []
    previous: _Line | None = None
    for item in items:
        if isinstance(item, Table):
            last = out[-1] if out else None
            if isinstance(last, Table) and last.rows[0] == item.rows[0] and previous is None:
                out[-1] = Table(last.rows + item.rows[1:])  # the header repeats on a new page
            else:
                out.append(item)
            previous = None
            continue
        same_page = previous is not None and previous.page == item.page
        gap = item.top - previous.bottom if previous is not None and same_page else 0.0
        if item.bold:
            _heading(out, item, previous, gap)
        else:
            _text(out, item, previous, gap)
        previous = item
    return out
