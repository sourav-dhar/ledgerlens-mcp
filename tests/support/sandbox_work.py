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


def crash(data: bytes, filename: str) -> NoReturn:
    """Dies of a signal mid-parse, as a native parser can on a crafted file."""
    del data, filename
    import os  # noqa: PLC0415
    import signal  # noqa: PLC0415

    os.kill(os.getpid(), signal.SIGSEGV)
    raise AssertionError  # not reached


def exit_early(data: bytes, filename: str) -> NoReturn:
    """Exits as a child that could not set up would, before any parsing."""
    del data, filename
    import os  # noqa: PLC0415

    os._exit(1)


def index_error(data: bytes, filename: str) -> NoReturn:
    """A parser bug that a particular file triggers."""
    del data, filename
    raise IndexError
