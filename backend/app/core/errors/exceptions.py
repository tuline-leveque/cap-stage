from .codes import ErrorCode


class AppError(Exception):
    code, status = ErrorCode.INTERNAL_ERROR, 500


class OfferNotFoundError(AppError):
    code, status = ErrorCode.OFFER_NOT_FOUND, 404


class SortNotSupportedError(AppError):
    code, status = ErrorCode.SORT_NOT_SUPPORTED, 422


class UnauthorizedError(AppError):
    code, status = ErrorCode.UNAUTHORIZED, 401


class ForbiddenError(AppError):
    code, status = ErrorCode.FORBIDDEN, 403


class IngestionRunningError(AppError):
    code, status = ErrorCode.INGESTION_ALREADY_RUNNING, 409