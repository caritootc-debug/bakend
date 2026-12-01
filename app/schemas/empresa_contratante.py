"""Esquemas de empresa_contratante. Catálogo de empresas contratantes."""


from pydantic import BaseModel, ConfigDict, Field


class EmpresaContratanteCreate(BaseModel):
    """Datos para registrar la empresa contratante."""

    nombre_empresa: str = Field(min_length=1, max_length=150)
    nit: str = Field(min_length=1, max_length=30)
    telefono: str | None = Field(default=None, max_length=20)
    correo: str | None = Field(default=None, max_length=150)


class EmpresaContratanteUpdate(BaseModel):
    """Actualización parcial: solo se modifican los campos enviados."""

    nombre_empresa: str | None = Field(default=None, max_length=150)
    nit: str | None = Field(default=None, max_length=30)
    telefono: str | None = Field(default=None, max_length=20)
    correo: str | None = Field(default=None, max_length=150)


class EmpresaContratanteResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre_empresa: str | None
    nit: str | None
    telefono: str | None
    correo: str | None
