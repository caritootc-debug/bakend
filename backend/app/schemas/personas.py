"""Esquemas de personas (RF-06.1). Nunca incluyen la contraseña ni su hash."""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, StringConstraints

from app.schemas.common import EstadoActivo

EstadoPersona = EstadoActivo
Genero = Literal["Femenino", "Masculino", "Otro"]

# Documento: letras, números y guion (máx. 20). Usuario: sin espacios (3 a 50).
Documento = Annotated[str, StringConstraints(strip_whitespace=True, pattern=r"^[A-Za-z0-9-]{1,20}$")]
NombreUsuario = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=3, max_length=50, pattern=r"^[A-Za-z0-9._@-]+$")
]
Telefono = Annotated[str, StringConstraints(strip_whitespace=True, max_length=20, pattern=r"^[0-9+()\-\s]{6,20}$")]
# En la edición solo se limita el largo: el formulario reenvía el valor guardado (puede ser un dato antiguo).
TelefonoEdicion = Annotated[str, StringConstraints(strip_whitespace=True, max_length=20)]


class PersonaCreate(BaseModel):
    """Datos para registrar una persona. `id` es el número de documento."""

    id: Documento
    nombres: str = Field(min_length=1, max_length=100)
    apellidos: str = Field(min_length=1, max_length=100)
    estado: EstadoPersona = "Activo"
    telefono: Telefono | None = None
    genero: Genero | None = None
    id_rol: int
    gmail: EmailStr | None = None
    nombre_usuario: NombreUsuario
    password: str = Field(min_length=12, max_length=128)
    id_tipo_documento: str = Field(min_length=1, max_length=10)
    correo: EmailStr | None = None


class PersonaUpdate(BaseModel):
    """Datos para actualizar una persona. Solo se modifican los campos enviados."""

    nombres: str | None = Field(default=None, min_length=1, max_length=100)
    apellidos: str | None = Field(default=None, min_length=1, max_length=100)
    estado: EstadoPersona | None = None
    telefono: TelefonoEdicion | None = None
    genero: Genero | None = None
    id_rol: int | None = None
    gmail: EmailStr | None = None
    nombre_usuario: NombreUsuario | None = None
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
