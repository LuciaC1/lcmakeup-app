from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse


class AppError(Exception):
    """Excepción base de dominio/aplicación traducible a respuesta HTTP."""

    status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR
    error_code: str = "internal_error"

    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)


class NotFoundError(AppError):
    """Recurso no encontrado."""

    status_code = status.HTTP_404_NOT_FOUND
    error_code = "not_found"


class ConflictError(AppError):
    """Conflicto con el estado actual (por ejemplo, email duplicado)."""

    status_code = status.HTTP_409_CONFLICT
    error_code = "conflict"


class UnauthorizedError(AppError):
    """Credenciales inválidas o token ausente/expirado."""

    status_code = status.HTTP_401_UNAUTHORIZED
    error_code = "unauthorized"


class ForbiddenError(AppError):
    """Usuario autenticado sin permisos sobre el recurso."""

    status_code = status.HTTP_403_FORBIDDEN
    error_code = "forbidden"


class ValidationError(AppError):
    """Error de validación de reglas de negocio."""

    status_code = status.HTTP_422_UNPROCESSABLE_CONTENT
    error_code = "validation_error"


class PayloadTooLargeError(AppError):
    """El archivo excede el tamaño máximo permitido."""

    status_code = status.HTTP_413_REQUEST_ENTITY_TOO_LARGE
    error_code = "payload_too_large"


class UnsupportedMediaTypeError(AppError):
    """Tipo de archivo no soportado."""

    status_code = status.HTTP_415_UNSUPPORTED_MEDIA_TYPE
    error_code = "unsupported_media_type"


class NotImplementedFeatureError(AppError):
    """Funcionalidad aún no implementada."""

    status_code = status.HTTP_501_NOT_IMPLEMENTED
    error_code = "not_implemented"


def register_exception_handlers(app: FastAPI) -> None:
    """Registra manejadores globales para traducir excepciones propias a HTTP."""

    @app.exception_handler(AppError)
    async def handle_app_error(_request: Request, exc: AppError) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": exc.message, "code": exc.error_code},
        )
