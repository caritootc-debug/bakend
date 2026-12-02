"""Excepciones de negocio de NOVARO'S.

Las capas de servicio lanzan estas excepciones y la capa API las traduce a
respuestas HTTP (código y mensaje) mediante `register_exception_handlers`.
"""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse


class AppError(Exception):
    """Error base de la aplicación."""

    status_code: int = 500
    default_message: str = "Error interno de la aplicación."

    def __init__(self, message: str | None = None) -> None:
        self.message = message or self.default_message
        super().__init__(self.message)


class NotFoundError(AppError):
    """El recurso solicitado no existe (por ejemplo, un operario o un lote)."""

    status_code = 404
    default_message = "Recurso no encontrado."


class ConflictError(AppError):
    """La operación choca con datos existentes (duplicados, estado inválido)."""

    status_code = 409
    default_message = "La operación entra en conflicto con los datos existentes."


class BusinessRuleError(AppError):
    """Se incumple una regla de negocio de las épicas (RN-xx)."""

    status_code = 422
    default_message = "La operación incumple una regla de negocio."


class PermissionDeniedError(AppError):
    """El usuario no tiene permiso sobre el recurso (p. ej. datos de otro operario)."""

    status_code = 403
    default_message = "No tienes permiso para realizar esta acción."


def register_exception_handlers(application: FastAPI) -> None:
    """Traduce las excepciones de negocio a respuestas JSON {"detail": mensaje}."""

    @application.exception_handler(AppError)
    async def app_error_handler(request: Request, exc: AppError) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": exc.message},
        )
