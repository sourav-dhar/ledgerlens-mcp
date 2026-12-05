"""Misbehaving parsers for the sandbox tests. They live here, importable by name, because
the sandbox's child process imports the function it runs."""

from typing import NoReturn


def spin(data: bytes, filename: str) -> NoReturn:
    """Never finishes: a parser stuck in a loop."""
    del data, filename
    while True:
        pass


def grow(data: bytes, filename: str) -> NoReturn:
    """Allocates until stopped: a parser inflating a bomb."""
    del data, filename
    hoard: list[bytes] = []
    while True:
        hoard.append(b"\1" * (64 * 1024 * 1024))
