"""
Servicio de autenticación de NOVARO'S.

Responsabilidades:
- Buscar a la persona por nombre de usuario.
- Verificar su contraseña (Argon2id).
- Comprobar que esté activa.
- Generar un JWT.
- Registrar la sesión en MySQL (user_sessions).
"""

from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import (
    create_access_token,
    verify_dummy_password,
    verify_password,
)
from app.domain.enums.rol_nombre import RolNombre
from app.domain.utils.datetime_utils import utc_now_naive
from app.domain.utils.estado_utils import es_estado_activo
from app.models.personas import Personas
from app.models.user_session import UserSession

MENSAJE_CREDENCIALES = "Nombre de usuario o contraseña incorrectos."


class AuthenticationError(Exception):
    """Error cuando las credenciales no son válidas."""


def _hash_almacenado(persona: Personas) -> str | None:
    """Convierte la columna VARBINARY en el hash de texto, o None si no es utilizable."""

    if persona.contrasena is None:
        return None

    try:
        return bytes(persona.contrasena).decode("utf-8")
    except UnicodeDecodeError:
        return None


def authenticate_user(
    db: Session,
    nombre_usuario: str,
    password: str,
    ip_address: str | None = None,
    user_agent: str | None = None,
) -> tuple[str, int]:
    """
    Autentica a la persona y registra una sesión.

    Retorna:
        (access_token, expires_in)
    """

    # 1. Buscar a la persona por nombre de usuario.
    persona = db.scalar(
        select(Personas).where(Personas.nombre_usuario == nombre_usuario.strip())
    )

    credencial = _hash_almacenado(persona) if persona is not None else None

    # 2. Comprobar credenciales.
    # El mismo mensaje (y un tiempo de respuesta similar) evita revelar si el usuario existe.
    if persona is None or credencial is None:
        verify_dummy_password(password)
        raise AuthenticationError(MENSAJE_CREDENCIALES)

    if not verify_password(password, credencial):
        raise AuthenticationError(MENSAJE_CREDENCIALES)

    # 3. Comprobar que la persona esté activa.
    if not es_estado_activo(persona.estado):
        raise AuthenticationError(MENSAJE_CREDENCIALES)

    # 4. Crear el JWT (con un jti único) y su vencimiento absoluto.
    access_token, jti, expires_at = create_access_token(persona.id)

    # 5. Registrar la sesión en MySQL (fechas UTC sin zona horaria).
    session_record = UserSession(
        user_id=persona.id,
        jti=jti,
        last_activity_at=utc_now_naive(),
        expires_at=expires_at.replace(tzinfo=None),
        is_active=True,
        ip_address=ip_address,
        user_agent=user_agent[:512] if user_agent else None,
    )

    try:
        db.add(session_record)
        db.commit()
    except SQLAlchemyError:
        db.rollback()
        raise

    # 6. Entregar el token y su duración en segundos.
    return access_token, settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60


def revoke_session(session_record: UserSession) -> None:
    """Marca una sesión como cerrada. No hace commit: lo hace quien llama."""

    session_record.is_active = False
    session_record.revoked_at = utc_now_naive()


def revoke_user_sessions(db: Session, user_id: str) -> None:
    """
    Revoca todas las sesiones activas de una persona (por ejemplo, al cambiar su
    contraseña o desactivarla). No hace commit: lo hace quien llama.
    """

    sesiones = db.scalars(
        select(UserSession).where(
            UserSession.user_id == user_id,
            UserSession.is_active.is_(True),
        )
    )

    for sesion in sesiones:
        revoke_session(sesion)


def panel_para_rol(nombre_rol: str | None) -> str:
    """Panel que debe cargar el frontend según el rol (RF-06.3)."""

    nombre = (nombre_rol or "").strip().lower()

    if nombre == RolNombre.ADMINISTRADOR.value.lower():
        return "administrador"

    if nombre == RolNombre.SUPERVISOR.value.lower():
        return "supervisor"

    return "operario"
