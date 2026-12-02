"""
Esquemas de autenticación de NOVARO'S.

El frontend envía el nombre de usuario y la contraseña. Si las credenciales son
correctas, el backend devuelve un token JWT.
"""

from typing import Literal

from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    """Datos que la persona envía para iniciar sesión."""

    nombre_usuario: str = Field(min_length=1, max_length=50)
    password: str = Field(min_length=1, max_length=128)


class TokenResponse(BaseModel):
    """Respuesta que entrega el backend cuando la autenticación es exitosa."""

    access_token: str
    token_type: Literal["bearer"] = "bearer"
    expires_in: int


class UsuarioActualResponse(BaseModel):
    """
    Perfil de la persona autenticada (RF-06.3).

    `panel` indica qué panel debe cargar el frontend según el rol.
    `operario_id` es el id de su registro de operario (None si no tiene).
    No incluye la contraseña ni su hash.
    """

    id: str
    nombres: str | None
    apellidos: str | None
    nombre_usuario: str | None
    correo: str | None
    estado: str | None
    id_rol: int | None
    rol: str | None
    panel: Literal["administrador", "supervisor", "operario"]
    operario_id: int | None
