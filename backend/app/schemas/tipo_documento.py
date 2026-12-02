"""Esquemas de tipo_documento. Catálogo de tipos de documento (RF-06.1)."""


from pydantic import BaseModel, ConfigDict, Field


class TipoDocumentoCreate(BaseModel):
    """Datos para registrar el tipo de documento."""

    id: str = Field(min_length=1, max_length=10)
    nombre_tipo: str = Field(min_length=1, max_length=100)
    descripcion: str | None = None


class TipoDocumentoUpdate(BaseModel):
    """Actualización parcial: solo se modifican los campos enviados."""

    nombre_tipo: str | None = Field(default=None, max_length=100)
    descripcion: str | None = None


class TipoDocumentoResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    nombre_tipo: str | None
    descripcion: str | None
