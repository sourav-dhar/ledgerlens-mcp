"""A rendered Markdown document as a flat list of blocks, for the formats that are not HTML.

Inline formatting is reduced to its text: the PDF and DOCX renderings are what a reader and a
parser see, and the parser keeps text only.
"""

from dataclasses import dataclass

from markdown_it import MarkdownIt
from markdown_it.token import Token


@dataclass(frozen=True)
class Heading:
    level: int
    text: str


@dataclass(frozen=True)
class Paragraph:
    text: str


@dataclass(frozen=True)
class Quote:
    text: str


@dataclass(frozen=True)
class Code:
    text: str


@dataclass(frozen=True)
class Items:
    ordered: bool
    items: tuple[str, ...]


@dataclass(frozen=True)
class Table:
    header: tuple[str, ...]
    rows: tuple[tuple[str, ...], ...]


type Block = Heading | Paragraph | Quote | Code | Items | Table

MARKDOWN = MarkdownIt("commonmark").enable("table")


def _inline(token: Token) -> str:
    return "".join(
        "\n" if child.type in ("softbreak", "hardbreak") else child.content
        for child in token.children or ()
    )


def blocks(markdown: str) -> list[Block]:
    """Headings, paragraphs, quotes, code, lists (one level: nested items are flattened) and
    tables, in document order."""
    tokens = MARKDOWN.parse(markdown)
    out: list[Block] = []
    i = 0
    while i < len(tokens):
        token = tokens[i]
        match token.type:
            case "heading_open":
                out.append(Heading(int(token.tag[1]), _inline(tokens[i + 1])))
                i += 3
            case "paragraph_open":
                out.append(Paragraph(_inline(tokens[i + 1])))
                i += 3
            case "fence" | "code_block":
                out.append(Code(token.content.rstrip("\n")))
                i += 1
            case "blockquote_open":
                end = _closing(tokens, i, "blockquote_close")
                texts = [_inline(t) for t in tokens[i:end] if t.type == "inline"]
                out.append(Quote("\n".join(texts)))
                i = end + 1
            case "bullet_list_open" | "ordered_list_open":
                close = token.type.replace("_open", "_close")
                end = _closing(tokens, i, close)
                items = tuple(_inline(t) for t in tokens[i:end] if t.type == "inline")
                out.append(Items(token.type == "ordered_list_open", items))
                i = end + 1
            case "table_open":
                end = _closing(tokens, i, "table_close")
                rows: list[tuple[str, ...]] = []
                row: list[str] = []
                for t in tokens[i:end]:
                    if t.type == "tr_open":
                        row = []
                    elif t.type == "inline":
                        row.append(_inline(t))
                    elif t.type == "tr_close":
                        rows.append(tuple(row))
                out.append(Table(rows[0], tuple(rows[1:])))
                i = end + 1
            case _:
                i += 1
    return out


def _closing(tokens: list[Token], start: int, close: str) -> int:
    """The index of the token that closes ``tokens[start]``, counting nested openings."""
    opening = tokens[start].type
    depth = 0
    for j in range(start, len(tokens)):
        if tokens[j].type == opening:
            depth += 1
        elif tokens[j].type == close:
            depth -= 1
            if depth == 0:
                return j
    msg = f"unclosed {opening}"
    raise ValueError(msg)
