"""Esquemas de operario. RF-06.3 Operarios y su asociación con la persona (documento)."""

from datetime import date

from pydantic import BaseModel, ConfigDict, Field


class OperarioCreate(BaseModel):
    """Datos para registrar el operario."""

    nombres: str = Field(min_length=1, max_length=100)
    apellidos: str = Field(min_length=1, max_length=100)
    estado: str = Field(default='Activo', max_length=20)
    telefono: str | None = Field(default=None, max_length=20)
    fecha_ingreso: date
    documento: str = Field(min_length=1, max_length=20)


class OperarioUpdate(BaseModel):
    """Actualización parcial: solo se modifican los campos enviados."""

    nombres: str | None = Field(default=None, max_length=100)
    apellidos: str | None = Field(default=None, max_length=100)
    estado: str | None = Field(default=None, max_length=20)
    telefono: str | None = Field(default=None, max_length=20)
    fecha_ingreso: date | None = None
    documento: str | None = Field(default=None, max_length=20)


class OperarioResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nombres: str | None
    apellidos: str | None
    estado: str | None
    telefono: str | None
    fecha_ingreso: date | None
    documento: str | None
