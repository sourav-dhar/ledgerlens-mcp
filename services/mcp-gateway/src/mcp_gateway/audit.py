"""The audit record a tool call leaves behind (security LLD §5).

Arguments are hashed, never stored: the record says which tool was called, by whom, on which
resources and with what outcome, and ``args_hash`` lets an investigator confirm what was
asked without the log becoming another copy of personal data.
"""

import hashlib
import json
import re
from collections.abc import Sequence
from typing import Any, cast

from pydantic import BaseModel, ConfigDict

from kosha_domain.vocabulary import AuditOutcome
from mcp_gateway.errors import ErrorCode

_RESOURCE_ID = re.compile(r"^[a-z]{3,4}_[0-7][0-9A-HJKMNP-TV-Z]{25}$")
MAX_RESOURCES = 50

UNASSIGNED = "unassigned"
"""The Role recorded for a verified caller who holds none."""

_DENIALS = frozenset({ErrorCode.FORBIDDEN, ErrorCode.UNAUTHENTICATED})


class AuditRecord(BaseModel):
    """The body of ``POST /v1/audit``; the actor is the signed caller, not a field."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    audit_id: str
    client_id: str
    roles: list[str]
    tool_name: str
    args_hash: str
    resource_ids: list[str]
    pii_unmasked: bool
    outcome: AuditOutcome
    error_code: str | None
    latency_ms: int
    trace_id: str | None


class AuditReceipt(BaseModel):
    model_config = ConfigDict(extra="ignore")

    audit_id: str


def args_hash(arguments: dict[str, Any] | None) -> str:
    """SHA-256 of the arguments in canonical JSON: sorted keys, no whitespace."""
    canonical = json.dumps(
        arguments or {}, sort_keys=True, separators=(",", ":"), ensure_ascii=False, default=str
    )
    return hashlib.sha256(canonical.encode()).hexdigest()


def resource_ids(arguments: dict[str, Any] | None) -> list[str]:
    """The identifiers among the arguments (``cus_…``, ``txn_…``), in order, without repeats."""
    found: list[str] = []

    def walk(value: object) -> None:
        if isinstance(value, str):
            if _RESOURCE_ID.match(value) and value not in found:
                found.append(value)
        elif isinstance(value, list | tuple):
            for item in cast("Sequence[object]", value):
                walk(item)
        elif isinstance(value, dict):
            for item in cast("dict[str, object]", value).values():
                walk(item)

    walk(arguments or {})
    return found[:MAX_RESOURCES]


def outcome_of(code: ErrorCode | None) -> AuditOutcome:
    """Success without an error, denied for a refused identity or scope, error otherwise."""
    if code is None:
        return AuditOutcome.SUCCESS
    return AuditOutcome.DENIED if code in _DENIALS else AuditOutcome.ERROR
