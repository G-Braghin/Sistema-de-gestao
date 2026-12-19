# core/exception_handlers.py
from http import HTTPStatus

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from src.core.exceptions import (
    AuthenticationError,
    BusinessRuleError,
    ConfigurationError,
    ConflictError,
    NotFoundError,
    PermissionDeniedError,
    SistemaErro,
    ValidationError,
)

STATUS_CODES = {
    NotFoundError: HTTPStatus.NOT_FOUND,
    ConflictError: HTTPStatus.CONFLICT,
    BusinessRuleError: HTTPStatus.UNPROCESSABLE_CONTENT,
    ValidationError: HTTPStatus.UNPROCESSABLE_CONTENT,
    AuthenticationError: HTTPStatus.UNAUTHORIZED,
    PermissionDeniedError: HTTPStatus.FORBIDDEN,
    ConfigurationError: HTTPStatus.INTERNAL_SERVER_ERROR,
}


def registrar_handlers(app: FastAPI):

    @app.exception_handler(SistemaErro)
    async def app_error_handler(
        request: Request,
        exc: SistemaErro,
    ) -> JSONResponse:
        status_code = STATUS_CODES.get(type(exc), 500)

        return JSONResponse(
            status_code=status_code,
            content={'detail': str(exc)},
        )
