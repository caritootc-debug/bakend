"""Esquemas de maquina. Máquinas de la planta."""


from pydantic import BaseModel, ConfigDict, Field


class MaquinaCreate(BaseModel):
    """Datos para registrar la máquina."""

    codigo_maquina: str = Field(min_length=1, max_length=20)
    tipo_maquina: str = Field(min_length=1, max_length=50)
    estado: str | None = Field(default=None, max_length=30)
    condiciones: str | None = None
    id_modulo: int | None = None


class MaquinaUpdate(BaseModel):
    """Actualización parcial: solo se modifican los campos enviados."""

    codigo_maquina: str | None = Field(default=None, max_length=20)
    tipo_maquina: str | None = Field(default=None, max_length=50)
    estado: str | None = Field(default=None, max_length=30)
    condiciones: str | None = None
    id_modulo: int | None = None


class MaquinaResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    codigo_maquina: str | None
    tipo_maquina: str | None
    estado: str | None
    condiciones: str | None
    id_modulo: int | None
