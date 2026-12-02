"""Esquemas de rol. RF-06.2 Gestionar roles."""


from pydantic import BaseModel, ConfigDict, Field


class RolCreate(BaseModel):
    """Datos para registrar el rol."""

    descripcion: str = Field(min_length=1, max_length=100)


class RolUpdate(BaseModel):
    """Actualización parcial: solo se modifican los campos enviados."""

    descripcion: str | None = Field(default=None, max_length=100)


class RolResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    descripcion: str | None
