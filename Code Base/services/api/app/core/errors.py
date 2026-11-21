"""Typed application errors → RFC 7807 problem+json."""

from __future__ import annotations

import contextlib

from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from slowapi.errors import RateLimitExceeded
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.logging import logger

PROBLEM_MEDIA_TYPE = "application/problem+json"

_HTTP_CODES = {
    400: ("bad_request", "Bad Request"),
    401: ("unauthorized", "Unauthorized"),
    403: ("forbidden", "Forbidden"),
    404: ("not_found", "Not Found"),
    405: ("method_not_allowed", "Method Not Allowed"),
    413: ("payload_too_large", "Payload Too Large"),
    429: ("rate_limited", "Too Many Requests"),
}


class AppError(Exception):
    status_code = 400
    code = "bad_request"
    title = "Bad Request"

    def __init__(self, detail: str | None = None, *, code: str | None = None) -> None:
        super().__init__(detail or self.title)
        self.detail = detail or self.title
        if code:
            self.code = code


class NotFoundError(AppError):
    status_code, code, title = 404, "not_found", "Not Found"


class ConflictError(AppError):
    status_code, code, title = 409, "conflict", "Conflict"


class UnauthorizedError(AppError):
    status_code, code, title = 401, "unauthorized", "Unauthorized"


class ForbiddenError(AppError):
    status_code, code, title = 403, "forbidden", "Forbidden"


class DomainValidationError(AppError):
    status_code, code, title = 422, "validation_error", "Unprocessable Entity"


class ExternalServiceError(AppError):
    status_code, code, title = 502, "external_service_error", "Bad Gateway"


def problem_body(
    status: int, title: str, detail: str, code: str, request_id: str | None = None, **extra
) -> dict:
    return {
        "type": "about:blank",
        "title": title,
        "status": status,
        "detail": detail,
        "code": code,
        "request_id": request_id,
        **extra,
    }


def _problem(
    request: Request,
    status: int,
    title: str,
    detail: str,
    code: str,
    headers: dict[str, str] | None = None,
    **extra,
) -> JSONResponse:
    body = problem_body(status, title, detail, code, getattr(request.state, "request_id", None), **extra)
    return JSONResponse(body, status_code=status, media_type=PROBLEM_MEDIA_TYPE, headers=headers)


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def _app_error(request: Request, exc: AppError) -> JSONResponse:
        return _problem(request, exc.status_code, exc.title, exc.detail, exc.code)

    @app.exception_handler(RequestValidationError)
    async def _validation(request: Request, exc: RequestValidationError) -> JSONResponse:
        return _problem(
            request,
            422,
            "Unprocessable Entity",
            "Invalid request",
            "validation_error",
            errors=jsonable_encoder(exc.errors(), custom_encoder={Exception: str}),
        )

    @app.exception_handler(StarletteHTTPException)
    async def _http(request: Request, exc: StarletteHTTPException) -> JSONResponse:
        code, title = _HTTP_CODES.get(exc.status_code, ("http_error", "HTTP Error"))
        detail = exc.detail if isinstance(exc.detail, str) else title
        return _problem(request, exc.status_code, title, detail, code, headers=exc.headers)

    @app.exception_handler(RateLimitExceeded)
    async def _rate_limited(request: Request, exc: RateLimitExceeded) -> JSONResponse:
        headers: dict[str, str] = {}
        with contextlib.suppress(AttributeError):
            headers["Retry-After"] = str(int(exc.limit.limit.get_expiry()))
        return _problem(
            request,
            429,
            "Too Many Requests",
            f"Rate limit exceeded: {exc.detail}",
            "rate_limited",
            headers=headers,
        )

    @app.exception_handler(Exception)
    async def _unhandled(request: Request, exc: Exception) -> JSONResponse:
        # Never leak stack traces or internals; the request id links the client error to the log line.
        logger.exception("unhandled_error", error_type=exc.__class__.__name__)
        return _problem(
            request, 500, "Internal Server Error", "An unexpected error occurred", "internal_error"
        )
