"""Esquemas de modulo. Módulos de la planta."""


from pydantic import BaseModel, ConfigDict, Field


class ModuloCreate(BaseModel):
    """Datos para registrar el módulo."""

    codigo_maquina: str | None = Field(default=None, max_length=50)
    nombre_modulo: str = Field(min_length=1, max_length=100)
    descripcion: str | None = None
    id_supervisor: str | None = Field(default=None, max_length=20)


class ModuloUpdate(BaseModel):
    """Actualización parcial: solo se modifican los campos enviados."""

    codigo_maquina: str | None = Field(default=None, max_length=50)
    nombre_modulo: str | None = Field(default=None, max_length=100)
    descripcion: str | None = None
    id_supervisor: str | None = Field(default=None, max_length=20)


class ModuloResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    codigo_maquina: str | None
    nombre_modulo: str | None
    descripcion: str | None
    id_supervisor: str | None
