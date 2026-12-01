"""Esquemas de referencia_pantalon. Catálogo de referencias de pantalón."""


from pydantic import BaseModel, ConfigDict, Field


class ReferenciaPantalonCreate(BaseModel):
    """Datos para registrar la referencia de pantalón."""

    codigo_referencia: str = Field(min_length=1, max_length=30)
    nombre_referencia: str = Field(min_length=1, max_length=100)
    descripcion: str | None = None
    observaciones: str | None = None


class ReferenciaPantalonUpdate(BaseModel):
    """Actualización parcial: solo se modifican los campos enviados."""

    codigo_referencia: str | None = Field(default=None, max_length=30)
    nombre_referencia: str | None = Field(default=None, max_length=100)
    descripcion: str | None = None
    observaciones: str | None = None


class ReferenciaPantalonResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    codigo_referencia: str | None
    nombre_referencia: str | None
    descripcion: str | None
    observaciones: str | None
