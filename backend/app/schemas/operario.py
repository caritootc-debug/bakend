"""Esquemas de operario. RF-06.3 Operarios y su asociación con la persona (documento)."""

from datetime import date
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from app.schemas.common import EstadoActivo

EstadoOperario = EstadoActivo
Telefono = Annotated[str, StringConstraints(strip_whitespace=True, max_length=20, pattern=r"^[0-9+()\-\s]{6,20}$")]
TelefonoEdicion = Annotated[str, StringConstraints(strip_whitespace=True, max_length=20)]
Documento = Annotated[str, StringConstraints(strip_whitespace=True, pattern=r"^[A-Za-z0-9-]{1,20}$")]


class OperarioCreate(BaseModel):
    """Datos para registrar el operario. `documento` debe ser el id de una persona existente."""

    nombres: str = Field(min_length=1, max_length=100)
    apellidos: str = Field(min_length=1, max_length=100)
    estado: EstadoOperario = "Activo"
    telefono: Telefono | None = None
    fecha_ingreso: date
    documento: Documento


class OperarioUpdate(BaseModel):
    """Actualización parcial: solo se modifican los campos enviados."""

    nombres: str | None = Field(default=None, min_length=1, max_length=100)
    apellidos: str | None = Field(default=None, min_length=1, max_length=100)
    estado: EstadoOperario | None = None
    telefono: TelefonoEdicion | None = None
    fecha_ingreso: date | None = None
    documento: Documento | None = None


class OperarioResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nombres: str | None
    apellidos: str | None
    estado: str | None
    telefono: str | None
    fecha_ingreso: date | None
    documento: str | None
