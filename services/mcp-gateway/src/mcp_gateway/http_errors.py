"""Refusals the gateway makes in HTTP, before MCP dispatch, in its own error body (LLD §4)."""

import uuid

from starlette.responses import JSONResponse

from mcp_gateway.errors import ErrorBody, ErrorCode


def error_response(
    status: int,
    code: ErrorCode,
    message: str,
    *,
    retry_after_s: float | None = None,
    headers: dict[str, str] | None = None,
) -> JSONResponse:
    """``{"error": {code, message, trace_id, retry_after_s?}}``, like a tool failure."""
    body = ErrorBody(
        code=code, message=message, trace_id=uuid.uuid4().hex, retry_after_s=retry_after_s
    )
    return JSONResponse(
        {"error": body.model_dump(mode="json", exclude_none=True)},
        status_code=status,
        headers=headers,
    )
