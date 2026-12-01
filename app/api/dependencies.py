"""
Dependencias de autenticación y autorización de NOVARO'S.

Comprueba:
- Firma y vencimiento del JWT.
- Existencia de la sesión en MySQL.
- Revocación de la sesión.
- Estado de la persona.
- Inactividad máxima (SESSION_INACTIVITY_MINUTES).
- Vencimiento absoluto (ACCESS_TOKEN_EXPIRE_MINUTES).
- Rol de la persona (Administrador / Supervisor).
"""

from datetime import timedelta

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import decode_access_token
from app.domain.enums.rol_nombre import RolNombre
from app.domain.utils.datetime_utils import utc_now_naive
from app.domain.utils.estado_utils import es_estado_activo
from app.infrastructure.database.session import get_db
from app.models.operario import Operario
from app.models.personas import Personas
from app.models.rol import Rol
from app.models.user_session import UserSession
from app.services.auth_service import revoke_session

bearer_scheme = HTTPBearer(auto_error=False)


def get_auth_context(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> tuple[UserSession, Personas]:
    """Valida el token y devuelve (sesión, persona) de la solicitud."""

    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="No autorizado. Inicia sesión nuevamente.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    # 1. Comprobar que exista el encabezado Authorization.
    if credentials is None:
        raise unauthorized

    # 2. Verificar la firma y el vencimiento del JWT.
    try:
        payload = decode_access_token(credentials.credentials)
        user_id = str(payload["sub"])
        jti = str(payload["jti"])
    except (jwt.InvalidTokenError, KeyError, ValueError, TypeError):
        raise unauthorized

    # 3. Buscar la sesión y su persona.
    result = db.execute(
        select(UserSession, Personas)
        .join(Personas, Personas.id == UserSession.user_id)
        .where(
            UserSession.jti == jti,
            UserSession.user_id == user_id,
        )
    ).first()

    if result is None:
        raise unauthorized

    session_record, persona = result

    # 4. Comprobar que la sesión siga activa.
    if not session_record.is_active or session_record.revoked_at:
        raise unauthorized

    # 5. Comprobar que la persona siga activa.
    if not es_estado_activo(persona.estado):
        raise unauthorized

    # 6. Trabajar con fechas UTC sin zona horaria,
    # porque las columnas MySQL son DateTime sin timezone.
    now = utc_now_naive()

    # 7. Comprobar vencimiento absoluto.
    if now >= session_record.expires_at:
        revoke_session(session_record)
        db.commit()
        raise unauthorized

    # 8. Comprobar inactividad.
    inactivity_limit = timedelta(minutes=settings.SESSION_INACTIVITY_MINUTES)

    if now - session_record.last_activity_at >= inactivity_limit:
        revoke_session(session_record)
        db.commit()
        raise unauthorized

    # 9. Actualizar actividad como máximo cada SESSION_ACTIVITY_UPDATE_MINUTES.
    update_interval = timedelta(minutes=settings.SESSION_ACTIVITY_UPDATE_MINUTES)

    if now - session_record.last_activity_at >= update_interval:
        session_record.last_activity_at = now
        db.commit()

    return session_record, persona


def get_current_user(
    context: tuple[UserSession, Personas] = Depends(get_auth_context),
) -> Personas:
    """Persona autenticada de la solicitud."""

    return context[1]


def nombre_rol_de(db: Session, persona: Personas) -> str | None:
    """Descripción del rol de la persona (None si no tiene rol)."""

    if persona.id_rol is None:
        return None

    rol = db.get(Rol, persona.id_rol)
    return rol.descripcion if rol is not None else None


def persona_tiene_rol(db: Session, persona: Personas, *roles: RolNombre) -> bool:
    """True si el rol de la persona coincide (sin distinguir mayúsculas) con alguno de `roles`."""

    permitidos = {rol.value.lower() for rol in roles}
    nombre = (nombre_rol_de(db, persona) or "").strip().lower()
    return nombre in permitidos


def require_roles(*roles: RolNombre):
    """Crea una dependencia que exige que la persona autenticada tenga alguno de los roles."""

    def dependency(
        persona: Personas = Depends(get_current_user),
        db: Session = Depends(get_db),
    ) -> Personas:
        if not persona_tiene_rol(db, persona, *roles):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="No tienes permiso para realizar esta acción.",
            )
        return persona

    return dependency


# Solo Administrador (gestión de personas, roles, eliminaciones sensibles).
get_current_admin = require_roles(RolNombre.ADMINISTRADOR)

# Administrador o Supervisor (gestión operativa: tareas, horarios, producción, catálogos).
get_current_staff = require_roles(RolNombre.ADMINISTRADOR, RolNombre.SUPERVISOR)


def operario_de_persona(db: Session, persona: Personas) -> Operario | None:
    """Operario asociado a la persona (operario.documento == personas.id), si existe."""

    return db.scalar(select(Operario).where(Operario.documento == persona.id))


def get_current_operario(
    persona: Personas = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Operario:
    """
    Operario asociado a la persona autenticada.

    Las consultas del empleado se filtran siempre por este operario (RNF-03).
    """

    operario = operario_de_persona(db, persona)

    if operario is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Tu usuario no está asociado a un operario.",
        )

    return operario
