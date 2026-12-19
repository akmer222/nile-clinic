import structlog
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.errors import (
    AppError,
    ConflictError,
    FileTooLargeError,
    LLMError,
    NotFoundError,
    UnreadableFileError,
    UnsupportedFileError,
)

log = structlog.get_logger(__name__)

STATUS = {
    NotFoundError: 404,
    ConflictError: 409,
    FileTooLargeError: 413,
    UnsupportedFileError: 415,
    UnreadableFileError: 422,
    LLMError: 503,
}


def error_response(status: int, code: str, message: str) -> JSONResponse:
    return JSONResponse(status_code=status, content={"error": {"code": code, "message": message}})


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def app_error_handler(request: Request, exc: AppError):
        return error_response(STATUS.get(type(exc), 400), exc.code, exc.message)

    @app.exception_handler(RequestValidationError)
    async def validation_handler(request: Request, exc: RequestValidationError):
        parts = [f"{'.'.join(str(p) for p in err['loc'])}: {err['msg']}" for err in exc.errors()]
        return error_response(422, "validation_error", "; ".join(parts))

    @app.exception_handler(StarletteHTTPException)
    async def http_handler(request: Request, exc: StarletteHTTPException):
        return error_response(exc.status_code, "http_error", str(exc.detail))

    @app.exception_handler(Exception)
    async def unexpected_handler(request: Request, exc: Exception):
        log.error("unhandled_error", exc_info=exc)
        return error_response(500, "internal_error", "Something went wrong")