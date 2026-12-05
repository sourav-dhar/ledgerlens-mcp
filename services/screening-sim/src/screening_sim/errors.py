"""One error body shape: ``{"error": {"code": ..., "message": ...}}`` (as in core-api)."""

from collections.abc import Mapping
from typing import Any, ClassVar

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel


class ErrorBody(BaseModel):
    code: str
    message: str


class ErrorResponse(BaseModel):
    """The body of every error answer."""

    error: ErrorBody


_RETRY_SOON = {"Retry-After": "1"}


class ApiError(Exception):
    status_code: ClassVar[int] = 500
    code: ClassVar[str] = "internal"
    headers: ClassVar[Mapping[str, str]] = {}

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class InvalidArgumentError(ApiError):
    status_code = 400
    code = "invalid_argument"


class UnavailableError(ApiError):
    status_code = 503
    code = "unavailable"
    headers = _RETRY_SOON


def _respond(status_code: int, code: str, message: str, headers: Mapping[str, str]) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={"error": {"code": code, "message": message}},
        headers=dict(headers),
    )


async def _api_error(_: Request, exc: Exception) -> JSONResponse:
    if not isinstance(exc, ApiError):  # registered for ApiError only
        raise exc
    return _respond(exc.status_code, exc.code, exc.message, exc.headers)


async def _invalid_argument(_: Request, exc: Exception) -> JSONResponse:
    if not isinstance(exc, RequestValidationError):  # registered for it only
        raise exc
    first = exc.errors()[0]
    if first["type"] == "json_invalid":
        return _respond(400, "invalid_argument", "the request body is not valid JSON", {})
    where = ".".join(str(part) for part in first["loc"] if part != "body")
    message = f"{where}: {first['msg']}" if where else str(first["msg"])
    return _respond(400, "invalid_argument", message, {})


def install_error_handlers(app: FastAPI) -> None:
    app.add_exception_handler(ApiError, _api_error)
    app.add_exception_handler(RequestValidationError, _invalid_argument)


def document_errors_truthfully(app: FastAPI) -> None:
    """Drop FastAPI's default 422 from the OpenAPI document: this service answers 400 instead."""
    default_openapi = app.openapi

    def openapi() -> dict[str, Any]:
        if app.openapi_schema is None:
            schema = default_openapi()
            for operations in schema["paths"].values():
                for operation in operations.values():
                    operation["responses"].pop("422", None)
            for name in ("HTTPValidationError", "ValidationError"):
                schema["components"]["schemas"].pop(name, None)
            app.openapi_schema = schema
        return app.openapi_schema

    app.openapi = openapi
