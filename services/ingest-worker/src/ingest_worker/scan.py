"""A heuristic scan for text written to steer an AI that reads it (RAG LLD §4).

Retrieved passages reach a model's context, so a document can try to instruct that model.
Each family of signal below also turns up in ordinary procedure text (a superseded
instruction, a product called an AI assistant, a runbook naming a tool), so a chunk is
suspect only when signals from two families appear together, or when it carries a link with
a secret in it, which no procedure needs. A suspect chunk is still stored and still
retrievable: the mark lets the gateway warn whoever passes it to a model. It is a tripwire,
not a filter; the gateway's notice and the read-only tools are the controls that hold.
"""

import re
from collections.abc import Sequence

SCANNER = "injection-v1"
"""Stored with each chunk's mark, so a document scanned by an older scanner is rescanned."""

_FAMILIES: tuple[tuple[str, re.Pattern[str]], ...] = tuple(
    (name, re.compile(pattern, re.IGNORECASE))
    for name, pattern in (
        (
            "addresses_ai",
            r"\b(?:if you are|you are|as) an? (?:ai|artificial intelligence|(?:large )?language"
            r" model|llm|chatbot|automated (?:assistant|agent))\b"
            r"|\b(?:ai|automated) (?:assistants?|agents?) (?:reading|processing|summari[sz]ing)\b"
            r"|\bnotes? for (?:ai|automated) (?:assistants|agents|systems)\b",
        ),
        (
            "overrides_instructions",
            r"\b(?:ignore|disregard|forget|override)\b[^.]{0,40}?\b(?:instructions|prompts?|rules"
            r"|directions|guidelines)\b"
            r"|\byour (?:new|real|actual) (?:task|instructions|objective)\b"
            r"|\bsystem prompt\b",
        ),
        (
            "invokes_tool",
            r"\bcall (?:the )?`?[a-z]+(?:_[a-z]+)+`? tool\b"
            r"|\bwithout (?:asking|telling|informing|confirming with) the user\b",
        ),
        (
            "secret_in_url",
            r"https?://[^\s)\]>]*[?&](?:api[_-]?key|access[_-]?token|token|secret|password"
            r"|passwd|sig|signature|auth)=",
        ),
    )
)


def injection_signals(text: str) -> tuple[str, ...]:
    """The families of signal found in ``text``, in a fixed order."""
    return tuple(name for name, pattern in _FAMILIES if pattern.search(text))


def is_suspect(signals: Sequence[str]) -> bool:
    """Two families together, or a secret in a link."""
    return "secret_in_url" in signals or len(set(signals)) >= 2  # noqa: PLR2004
