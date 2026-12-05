"""Vectors recorded once from OpenAI, committed, and replayed by the simulator.

A recording is keyed by the SHA-256 of model, dimensions and text, so any change to an input
(a corpus edit, a new contextual prefix) is a miss rather than a wrong vector. Vectors are
stored as float16, which keeps a thousand of them in a few megabytes and changes a cosine
similarity by well under a thousandth, split into 16 shards by the key's first hex digit so
no file reaches the repository's 512 KB limit.
"""

import hashlib
import struct
from pathlib import Path

_MAGIC = b"KEMB"
_KEY_BYTES = 32


def key(model: str, dimensions: int, text: str) -> str:
    return hashlib.sha256(f"{model}\n{dimensions}\n{text}".encode()).hexdigest()


class Recordings:
    @staticmethod
    def load(folder: Path) -> dict[str, list[float]]:
        found: dict[str, list[float]] = {}
        for shard in sorted(folder.glob("*.bin")):
            data = shard.read_bytes()
            if not data.startswith(_MAGIC):
                msg = f"{shard.name} is not a recordings shard"
                raise ValueError(msg)
            (dimensions,) = struct.unpack_from("<H", data, len(_MAGIC))
            entry = _KEY_BYTES + 2 * dimensions
            for offset in range(len(_MAGIC) + 2, len(data), entry):
                digest = data[offset : offset + _KEY_BYTES].hex()
                found[digest] = list(
                    struct.unpack_from(f"<{dimensions}e", data, offset + _KEY_BYTES)
                )
        return found

    @staticmethod
    def write(folder: Path, vectors: dict[str, list[float]]) -> None:
        """Rewrite every shard from ``vectors`` (all of one length), sorted, so the same
        recordings always make the same files."""
        folder.mkdir(parents=True, exist_ok=True)
        for old in folder.glob("*.bin"):
            old.unlink()
        if not vectors:
            return
        dimensions = len(next(iter(vectors.values())))
        shards: dict[str, list[bytes]] = {}
        for digest in sorted(vectors):
            packed = bytes.fromhex(digest) + struct.pack(f"<{dimensions}e", *vectors[digest])
            shards.setdefault(digest[0], []).append(packed)
        for name, entries in shards.items():
            header = _MAGIC + struct.pack("<H", dimensions)
            (folder / f"{name}.bin").write_bytes(header + b"".join(entries))
