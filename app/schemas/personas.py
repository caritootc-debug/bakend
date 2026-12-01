"""Esquemas de personas (RF-06.1). Nunca incluyen la contraseña ni su hash."""

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class PersonaCreate(BaseModel):
    """Datos para registrar una persona. `id` es el número de documento."""

    id: str = Field(min_length=1, max_length=20)
    nombres: str = Field(min_length=1, max_length=100)
    apellidos: str = Field(min_length=1, max_length=100)
    estado: str = Field(default="Activo", min_length=1, max_length=20)
    telefono: str | None = Field(default=None, max_length=20)
    genero: str | None = Field(default=None, max_length=20)
    id_rol: int
    gmail: EmailStr | None = None
    nombre_usuario: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=12, max_length=128)
    id_tipo_documento: str = Field(min_length=1, max_length=10)
    correo: EmailStr | None = None


class PersonaUpdate(BaseModel):
    """Datos para actualizar una persona. Solo se modifican los campos enviados."""

    nombres: str | None = Field(default=None, min_length=1, max_length=100)
    apellidos: str | None = Field(default=None, min_length=1, max_length=100)
    estado: str | None = Field(default=None, min_length=1, max_length=20)
    telefono: str | None = Field(default=None, max_length=20)
    genero: str | None = Field(default=None, max_length=20)
    id_rol: int | None = None
    gmail: EmailStr | None = None
    nombre_usuario: str | None = Field(default=None, min_length=3, max_length=50)
    password: str | None = Field(default=None, min_length=12, max_length=128)
    id_tipo_documento: str | None = Field(default=None, min_length=1, max_length=10)
    correo: EmailStr | None = None


class PersonaResponse(BaseModel):
    """Información pública de una persona (sin contraseña)."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    nombres: str | None
    apellidos: str | None
    estado: str | None
    telefono: str | None
    genero: str | None
    id_rol: int | None
    gmail: str | None
    nombre_usuario: str | None
    id_tipo_documento: str | None
    correo: str | None
