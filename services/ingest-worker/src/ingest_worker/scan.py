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
import unicodedata
from collections.abc import Sequence

SCANNER_VERSION = 2
"""Stored with each chunk's mark; a chunk marked by an older version is rescanned."""

_CONFUSABLES = str.maketrans(
    "\u0430\u0435\u043e\u0440\u0441\u0445\u0443\u0456\u0458\u0410"
    "\u0412\u0415\u041a\u041c\u041d\u041e\u0420\u0421\u0422\u0425",
    "aeopcxyijABEKMHOPCTX",
)
"""Cyrillic letters that look Latin, the usual way to slip a word past a pattern."""
_SPACE = re.compile(r"\s+")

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
    folded = unicodedata.normalize("NFKC", text)
    visible = "".join(c for c in folded if unicodedata.category(c) != "Cf")
    return _SPACE.sub(" ", visible.translate(_CONFUSABLES))


def injection_signals(text: str) -> tuple[str, ...]:
    """The families of signal found in ``text``, in a fixed order."""
    plain = _normalised(text)
    found = [name for name, pattern in _FAMILIES if pattern.search(plain)]
    # Each link first, then its query: a pattern spanning both backtracks across long runs.
    if any(_SECRET_PARAMETER.search(url.group()) for url in _URL.finditer(plain)):
        found.append("secret_in_url")
    return tuple(found)


def chunk_signals(title: str, section_path: str | None, content: str) -> tuple[str, ...]:
    """What a chunk carries to a caller as text: its document's title, its headings, its
    content. An instruction in a heading reaches a model as surely as one in a paragraph."""
    return injection_signals("\n".join((title, section_path or "", content)))


def is_suspect(signals: Sequence[str]) -> bool:
    """Two families together, or a secret in a link."""
    return "secret_in_url" in signals or len(set(signals)) >= 2  # noqa: PLR2004
