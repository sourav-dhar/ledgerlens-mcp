"""Name normalisation and similarity scoring."""

import unicodedata
from difflib import SequenceMatcher
from typing import Final, Literal

from pydantic import BaseModel, Field

from screening_sim.watchlists import WATCHLISTS, ListSource

POTENTIAL_THRESHOLD: Final = 0.75
MAX_MATCHES: Final = 5
TRUE_THRESHOLD: Final = 0.92

Decision = Literal["clear", "potential_match", "true_match"]


class Match(BaseModel):
    list_source: ListSource
    matched_name: str
    match_score: float = Field(ge=0.0, le=1.0)


def normalise(name: str) -> str:
    """Make spellings of one name comparable.

    Compatibility-decompose (full-width letters become plain ones, accents split off as
    combining marks), casefold, then keep only letters, digits and whitespace: that drops the
    marks along with the punctuation. The result is empty when the name has neither letters
    nor digits.
    """
    decomposed = unicodedata.normalize("NFKD", name).casefold()
    kept = "".join(ch for ch in decomposed if ch.isalnum() or ch.isspace())
    return " ".join(kept.split())


def _token_sorted(name: str) -> str:
    return " ".join(sorted(name.split()))


def similarity(left: str, right: str) -> float:
    """The better of the names as written and with their words sorted, so word order is moot."""
    as_written = SequenceMatcher(None, left, right).ratio()
    sorted_words = SequenceMatcher(None, _token_sorted(left), _token_sorted(right)).ratio()
    return max(as_written, sorted_words)


def find_matches(name: str) -> list[Match]:
    normalised = normalise(name)
    matches = [
        Match(
            list_source=source,
            matched_name=entry,
            match_score=round(similarity(normalised, normalise(entry)), 3),
        )
        for source, entries in WATCHLISTS.items()
        for entry in entries
    ]
    qualifying = [m for m in matches if m.match_score >= POTENTIAL_THRESHOLD]
    return sorted(qualifying, key=lambda m: m.match_score, reverse=True)[:MAX_MATCHES]


def decide(matches: list[Match]) -> Decision:
    best = max((m.match_score for m in matches), default=0.0)
    if best >= TRUE_THRESHOLD:
        return "true_match"
    return "potential_match" if matches else "clear"
