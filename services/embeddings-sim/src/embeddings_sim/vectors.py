"""A stand-in vector for text that was never recorded: words hashed into the dimensions and
normalised. Deterministic, so a test sees the same vector every run, and lexical, so texts
that share words are close, which keeps ad-hoc queries meaningful in local runs."""

import hashlib
import math
import re

_WORD = re.compile(r"\w+")


def synthetic(text: str, dimensions: int) -> list[float]:
    vector = [0.0] * dimensions
    for word in _WORD.findall(text.lower()) or [text]:
        digest = hashlib.sha256(word.encode()).digest()
        index = int.from_bytes(digest[:4]) % dimensions
        vector[index] += 1.0 if digest[4] % 2 else -1.0
    norm = math.sqrt(math.fsum(v * v for v in vector)) or 1.0
    return [v / norm for v in vector]
