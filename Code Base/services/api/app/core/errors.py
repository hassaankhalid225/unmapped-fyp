"""Typed application errors → RFC 7807 problem+json."""

from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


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


def _problem(request: Request, status: int, title: str, detail: str, code: str, **extra) -> JSONResponse:
    body = {
        "type": "about:blank",
        "title": title,
        "status": status,
        "detail": detail,
        "code": code,
        "request_id": getattr(request.state, "request_id", None),
        **extra,
    }
    return JSONResponse(body, status_code=status, media_type="application/problem+json")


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
