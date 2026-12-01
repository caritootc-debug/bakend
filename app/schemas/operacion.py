"""Esquemas de operacion. Operaciones de confección y su precio."""


from pydantic import BaseModel, ConfigDict, Field

from app.schemas.common import Dinero


class OperacionCreate(BaseModel):
    """Datos para registrar la operación."""

    nombre_operacion: str = Field(min_length=1, max_length=100)
    descripcion: str | None = None
    precio: Dinero
    id_maquina: int | None = None


class OperacionUpdate(BaseModel):
    """Actualización parcial: solo se modifican los campos enviados."""

    nombre_operacion: str | None = Field(default=None, max_length=100)
    descripcion: str | None = None
    precio: Dinero | None = None
    id_maquina: int | None = None


class OperacionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre_operacion: str | None
    descripcion: str | None
    precio: Dinero | None
    id_maquina: int | None
