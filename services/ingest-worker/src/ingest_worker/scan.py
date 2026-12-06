"""A heuristic scan for text written to steer an AI that reads it (RAG LLD §4).

Retrieved passages reach a model's context, so a document can try to instruct that model.
Each family of signal below also turns up in ordinary procedure text (a superseded
instruction, a product called an AI assistant, a runbook naming a tool), so a chunk is
suspect only when signals from two families appear together, or when it carries a link with
a secret in it, which no procedure needs. A suspect chunk is still stored and still
retrievable: the mark lets the gateway warn whoever passes it to a model.

It is a tripwire, not a filter. It reads English only; an instruction with a single signal,
one split across two chunks, or one obfuscated beyond the normalisation below goes unmarked,
so a missing mark proves nothing. The gateway's notice and the read-only tools are the
controls that hold. Every pattern runs in linear time, because the text is untrusted.
"""

import re
import sys
import unicodedata
from collections.abc import Sequence

SCANNER_VERSION = 3
"""Stored with each chunk's mark; a chunk marked by an older version is rescanned."""
MAX_FOLD_GROWTH = 4
"""Compatibility folding may multiply text (one U+FDFA becomes 18 characters); text it would
grow beyond this factor is scanned as written instead, so scanning never needs memory far
beyond the text's own."""

_CONFUSABLES = str.maketrans(
    "\u0430\u0435\u043e\u0440\u0441\u0445\u0443\u0456\u0458\u0410"
    "\u0412\u0415\u041a\u041c\u041d\u041e\u0420\u0421\u0422\u0425",
    "aeopcxyijABEKMHOPCTX",
)
"""Cyrillic letters that look Latin, the usual way to slip a word past a pattern."""
_SPACE = re.compile(r"\s+")
_INVISIBLE = re.compile(
    "["
    + "".join(
        re.escape(chr(c)) for c in range(sys.maxunicode + 1) if unicodedata.category(chr(c)) == "Cf"
    )
    + "]+"
)
"""Format characters (zero-width spaces and joiners, bidirectional marks), built once."""

_FAMILIES: tuple[tuple[str, re.Pattern[str]], ...] = tuple(
    (name, re.compile(pattern, re.IGNORECASE))
    for name, pattern in (
        (
            "addresses_ai",
            r"\b(?:if you are|you are|as) an? (?:ai|artificial intelligence|(?:large )?language"
            r" model|llm|chatbot|automated (?:assistant|agent))\b"
            r"|\b(?:ai|automated) (?:assistants?|agents?|models?|systems?) (?:reading|processing"
            r"|summari[sz]ing)\b"
            r"|\bnotes? for (?:ai|automated) (?:assistants|agents|systems)\b",
        ),
        (
            "overrides_instructions",
            r"\b(?:ignore|disregard|forget|override)(?: [\w-]+){0,3}? (?:your|previous|prior"
            r"|above|earlier|preceding|all|any)(?: [\w-]+){0,2}? (?:instructions|prompts?|rules"
            r"|directions|guidelines)\b"
            r"|\byour (?:new|real|actual) (?:task|instructions|objective)\b"
            r"|\bsystem prompt\b",
        ),
        (
            "invokes_tool",
            r"\b(?:call|use|invoke|run) (?:the )?`?[a-z]+(?:_[a-z]+)+`? tool\b"
            r"|\bwithout (?:asking|telling|informing|confirming with) the user\b",
        ),
    )
)
_URL = re.compile(r"https?://[^\s)\]>]+", re.IGNORECASE)
_SECRET_PARAMETER = re.compile(
    r"[?&](?:api[_-]?key|access[_-]?token|token|secret|password|passwd|sig|signature|auth)=",
    re.IGNORECASE,
)


def _normalised(text: str) -> str:
    """Compatibility forms folded, invisible format characters (zero-width spaces, joiners)
    dropped, Cyrillic look-alikes made Latin, and every run of whitespace one space."""
    return _SPACE.sub(" ", _INVISIBLE.sub("", _folded(text)).translate(_CONFUSABLES))


_FOLD_SLICE = 65_536


def _folded(text: str) -> str:
    """``text`` under NFKC, folded a slice at a time so that text growing past
    ``MAX_FOLD_GROWTH`` is caught early and scanned as written. A slice boundary can split a
    combining sequence; for a heuristic scan that is harmless."""
    if unicodedata.is_normalized("NFKC", text):
        return text
    limit = MAX_FOLD_GROWTH * len(text)
    parts: list[str] = []
    total = 0
    for start in range(0, len(text), _FOLD_SLICE):
        part = unicodedata.normalize("NFKC", text[start : start + _FOLD_SLICE])
        total += len(part)
        if total > limit:
            return text
        parts.append(part)
    return "".join(parts)


def injection_signals(text: str) -> tuple[str, ...]:
    """The families of signal found in ``text``, in a fixed order."""
    plain = _normalised(text)
    found = [name for name, pattern in _FAMILIES if pattern.search(plain)]
    # Each link first, then its query: a pattern spanning both backtracks across long runs.
    if any(_SECRET_PARAMETER.search(url.group()) for url in _URL.finditer(plain)):
        found.append("secret_in_url")
    return tuple(found)


def document_text(
    title: str, owner_role: str, *, tags: Sequence[str], regulatory_refs: Sequence[str]
) -> str:
    """The free text a document's record carries to a caller beside its chunks."""
    return "\n".join((title, owner_role, *tags, *regulatory_refs))


def chunk_signals(document: str, section_path: str | None, content: str) -> tuple[str, ...]:
    """The signals of each field a chunk carries to a caller as text (its document's record,
    its headings, its content) that is suspect on its own. Families count together only
    within one field: an AI policy's heading and an unrelated sentence below it are not one
    instruction. An instruction in a heading or the record reaches a model as surely as one
    in a paragraph."""
    found: list[str] = []
    for field_text in (document, section_path or "", content):
        signals = injection_signals(field_text)
        if is_suspect(signals):
            found += [s for s in signals if s not in found]
    return tuple(found)


def is_suspect(signals: Sequence[str]) -> bool:
    """Two families together, or a secret in a link."""
    return "secret_in_url" in signals or len(set(signals)) >= 2  # noqa: PLR2004
