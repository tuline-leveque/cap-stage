"""Point unique de réception des erreurs."""
import logging
import uuid

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError, OperationalError
from starlette.exceptions import HTTPException

from .codes import ErrorCode
from .exceptions import AppError

VALIDATION_CODES = {"less_than_equal": ErrorCode.VALUE_TOO_LARGE,
                    "greater_than_equal": ErrorCode.VALUE_TOO_SMALL,
                    "greater_than": ErrorCode.VALUE_TOO_SMALL}


def _response(code: ErrorCode, status: int, details: list | None = None) -> JSONResponse:
    return JSONResponse({"error": {"code": code, "params": {}, "details": details or [],
                                   "request_id": uuid.uuid4().hex[:8]}}, status)


def _handle(_: Request, error: Exception) -> JSONResponse:
    if isinstance(error, AppError):
        return _response(error.code, error.status)
    if isinstance(error, RequestValidationError):
        return _response(ErrorCode.VALIDATION_ERROR, 422, [
            {"field": str(e["loc"][-1]), "code": VALIDATION_CODES.get(e["type"], ErrorCode.INVALID_VALUE)}
            for e in error.errors()])
    if isinstance(error, HTTPException):
        return _response(ErrorCode.HTTP_ERROR, error.status_code)
    if isinstance(error, IntegrityError):
        return _response(ErrorCode.CONFLICT, 409)
    if isinstance(error, OperationalError):
        return _response(ErrorCode.DATABASE_UNAVAILABLE, 503)
    logging.error("Erreur imprévue", exc_info=error)
    return _response(ErrorCode.INTERNAL_ERROR, 500)


def register_error_handlers(app: FastAPI) -> None:
    for kind in (AppError, RequestValidationError, HTTPException, IntegrityError,
                 OperationalError, Exception):
        app.add_exception_handler(kind, _handle)