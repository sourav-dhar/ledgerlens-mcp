"""Signed fault injection (resilience LLD §9): the header, and the transport that applies it.

An operator arms a fault with ``X-Kosha-Chaos``; the stage (``middleware/chaos.py``) verifies
it and holds the result in `ARMED` for the call. `ChaosTransport` sits under a downstream's
HTTP client and, on each attempt, applies the fault if it is aimed at that downstream, so the
failure it injects travels the same retry policy, breaker and error mapping a real one would.
"""

import asyncio
import base64
import hashlib
import hmac
import random
from collections.abc import Awaitable, Callable
from contextvars import ContextVar
from dataclasses import dataclass
from enum import StrEnum

import httpx

from kosha_domain.signing import MIN_KEY_BYTES

HEADER = "X-Kosha-Chaos"
VERSION = "v1"


class Fault(StrEnum):
    LATENCY = "latency"
    ERROR = "error"
    TIMEOUT = "timeout"
    RESET = "reset"
    LOST = "lost"


class Target(StrEnum):
    """The downstreams this gateway can break. ``openai`` and ``postgres``, which the LLD's
    table also names, are not gateway dependencies: a header aimed at them is ignored."""

    CORE_API = "core-api"
    SCREENING_SIM = "screening-sim"


class Refusal(StrEnum):
    """Why a header was ignored: the reason code logged, never the key or the signature."""

    NO_KEY = "no_key"
    NOT_OPERATOR = "not_operator"
    NOT_MACHINE_CLIENT = "not_machine_client"
    CLIENT_MISMATCH = "client_mismatch"
    MALFORMED = "malformed"
    BAD_SIGNATURE = "bad_signature"
    UNSUPPORTED_VERSION = "unsupported_version"
    EXPIRED = "expired"
    TOO_FAR_AHEAD = "too_far_ahead"
    UNKNOWN_TARGET = "unknown_target"
    UNKNOWN_FAULT = "unknown_fault"
    BAD_NUMBER = "bad_number"


MAX_LIFETIME_S = 15 * 60
MAX_LATENCY_MS = 60_000
MAX_NUMBER_CHARS = 20
"""Longer than any honest ``exp`` or ``ms``: a longer whole number is refused unread, because
``int()`` raises on thousands of digits (Python's own limit) and so would break the call."""
_FIELDS = frozenset({"client", "target", "fault", "ms", "p", "exp"})
_REQUIRED = frozenset({"client", "target", "fault", "exp"})


@dataclass(frozen=True, slots=True)
class ArmedFault:
    """A verified instruction to break calls to one downstream."""

    target: Target
    fault: Fault
    ms: int
    p: float
    expires: int


ARMED: ContextVar[ArmedFault | None] = ContextVar("kosha_chaos_armed", default=None)
"""The fault armed for the tool call running in this task, if any."""


@dataclass(frozen=True, slots=True)
class Effects:
    """What a fault does to the world; a test replaces both so no test waits or gambles."""

    sleep: Callable[[float], Awaitable[None]] = asyncio.sleep
    random: Callable[[], float] = random.random


def _signature(key: bytes, payload: str) -> str:
    if len(key) < MIN_KEY_BYTES:  # an empty key would let anyone sign
        msg = f"a chaos key must be at least {MIN_KEY_BYTES} bytes"
        raise ValueError(msg)
    digest = hmac.new(key, payload.encode(), hashlib.sha256).digest()
    return base64.urlsafe_b64encode(digest).rstrip(b"=").decode()


def _fields(payload: str) -> dict[str, str] | None:
    """``name=value`` pairs after the version, each allowed name once; ``None`` if it is not so."""
    found: dict[str, str] = {}
    for part in payload.split(";")[1:]:
        name, sep, value = part.partition("=")
        if not sep or name not in _FIELDS or name in found:
            return None
        found[name] = value
    return found if found.keys() >= _REQUIRED else None


def _whole(text: str) -> int | None:
    ok = text.isascii() and text.isdecimal() and len(text) <= MAX_NUMBER_CHARS
    return int(text) if ok else None


class _Refused(Exception):  # noqa: N818 (a verdict, not a failure)
    def __init__(self, reason: Refusal) -> None:
        super().__init__(reason.value)
        self.reason = reason


def _enum[E: StrEnum](kind: type[E], text: str, reason: Refusal) -> E:
    try:
        return kind(text)
    except ValueError:
        raise _Refused(reason) from None


def _verified(value: str, key: bytes, client_id: str) -> dict[str, str]:
    """The header's fields once its signature, checked in constant time, its version and the
    client it was minted for hold."""
    payload, sep, given = value.rpartition(";sig=")
    if not sep:
        raise _Refused(Refusal.MALFORMED)
    if not hmac.compare_digest(_signature(key, payload).encode(), given.encode()):
        raise _Refused(Refusal.BAD_SIGNATURE)
    if payload.split(";")[0] != VERSION:
        raise _Refused(Refusal.UNSUPPORTED_VERSION)
    fields = _fields(payload)
    if fields is None:
        raise _Refused(Refusal.MALFORMED)
    if fields["client"] != client_id:
        raise _Refused(Refusal.CLIENT_MISMATCH)
    return fields


def _arm(fields: dict[str, str], *, now: float) -> ArmedFault:
    expires = _whole(fields["exp"])
    millis = _whole(fields.get("ms", "0"))
    try:
        p = float(fields.get("p", "1"))  # however long, a float is inf or fine, never an error
    except ValueError:
        raise _Refused(Refusal.BAD_NUMBER) from None
    if expires is None or millis is None or millis > MAX_LATENCY_MS or not 0 <= p <= 1:
        raise _Refused(Refusal.BAD_NUMBER)
    if expires <= now:
        raise _Refused(Refusal.EXPIRED)
    if expires > now + MAX_LIFETIME_S:
        raise _Refused(Refusal.TOO_FAR_AHEAD)
    target = _enum(Target, fields["target"], Refusal.UNKNOWN_TARGET)
    fault = _enum(Fault, fields["fault"], Refusal.UNKNOWN_FAULT)
    return ArmedFault(target, fault, millis, p, expires)


def parse(value: str, key: bytes, *, now: float, client_id: str) -> ArmedFault | Refusal:
    """The fault ``value`` arms for the verified caller ``client_id``, or why it must be
    ignored. The signature is checked before any field is believed.

    Raises:
        ValueError: if ``key`` is too short to sign with (a misconfiguration, not a header).
    """
    try:
        return _arm(_verified(value, key, client_id), now=now)
    except _Refused as refused:
        return refused.reason


class ChaosTransport(httpx.AsyncBaseTransport):
    """``inner`` with the armed fault applied to requests for ``target``."""

    def __init__(
        self,
        inner: httpx.AsyncBaseTransport,
        *,
        target: Target,
        effects: Effects | None = None,
    ) -> None:
        self._inner = inner
        self._target = target
        self._effects = effects or Effects()

    async def handle_async_request(self, request: httpx.Request) -> httpx.Response:
        armed = ARMED.get()
        if armed is None or armed.target != self._target or self._effects.random() >= armed.p:
            return await self._inner.handle_async_request(request)
        match armed.fault:
            case Fault.LATENCY:
                await self._effects.sleep(armed.ms / 1000)
                return await self._inner.handle_async_request(request)
            case Fault.ERROR:
                return httpx.Response(
                    503,
                    headers={"Retry-After": "1"},
                    json={"error": {"code": "unavailable", "message": "injected by chaos"}},
                )
            case Fault.TIMEOUT:
                await asyncio.Event().wait()  # until the caller's attempt cap cancels us
                raise AssertionError  # pragma: no cover — nothing sets the event
            case Fault.RESET:
                msg = "connection reset (injected by chaos)"
                raise httpx.ConnectError(msg, request=request)
            case Fault.LOST:
                response = await self._inner.handle_async_request(request)
                try:
                    await response.aread()  # the request was delivered and the answer produced
                finally:
                    await response.aclose()
                msg = "the answer was lost (injected by chaos)"
                raise httpx.ReadTimeout(msg, request=request)

    async def __aenter__(self) -> "ChaosTransport":
        await self._inner.__aenter__()
        return self

    async def aclose(self) -> None:
        await self._inner.aclose()
