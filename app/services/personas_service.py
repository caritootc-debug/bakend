"""
Servicio de personas (RF-06.1).

La contraseña se recibe en texto solo para convertirla en un hash Argon2id; se
guarda como bytes UTF-8 en `personas.contraseña` y nunca se devuelve.
"""

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import BusinessRuleError, ConflictError, NotFoundError
from app.core.security import hash_password
from app.domain.utils.estado_utils import es_estado_activo
from app.models.personas import Personas
from app.models.rol import Rol
from app.models.tipo_documento import TipoDocumento
from app.schemas.personas import PersonaCreate, PersonaUpdate
from app.services.auth_service import revoke_user_sessions
from app.services.crud_base import ensure_exists


def _hash_como_bytes(password: str) -> bytes:
    try:
        return hash_password(password).encode("utf-8")
    except ValueError as exc:
        raise BusinessRuleError(str(exc)) from exc


def _verificar_usuario_unico(
    db: Session,
    nombre_usuario: str,
    persona_id: str | None,
) -> None:
    existente = db.scalar(
        select(Personas).where(Personas.nombre_usuario == nombre_usuario)
    )

    if existente is not None and existente.id != persona_id:
        raise ConflictError("Ese nombre de usuario ya está registrado.")


def listar_personas(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    id_rol: int | None = None,
    estado: str | None = None,
) -> list[Personas]:
    stmt = select(Personas)

    if id_rol is not None:
        stmt = stmt.where(Personas.id_rol == id_rol)

    if estado is not None:
        stmt = stmt.where(Personas.estado == estado)

    stmt = stmt.order_by(Personas.id).offset(skip).limit(limit)
    return list(db.scalars(stmt))


def obtener_persona(db: Session, persona_id: str) -> Personas:
    persona = db.get(Personas, persona_id)

    if persona is None:
        raise NotFoundError("No se encontró la persona solicitada.")

    return persona


def crear_persona(db: Session, data: PersonaCreate) -> Personas:
    if db.get(Personas, data.id) is not None:
        raise ConflictError("Ya existe una persona con ese documento.")

    _verificar_usuario_unico(db, data.nombre_usuario, persona_id=None)
    ensure_exists(db, Rol, data.id_rol, "el rol")
    ensure_exists(db, TipoDocumento, data.id_tipo_documento, "el tipo de documento")

    valores = data.model_dump(exclude={"password"})
    persona = Personas(**valores, contrasena=_hash_como_bytes(data.password))

    try:
        db.add(persona)
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise ConflictError(
            "No se pudo guardar: hay datos duplicados o referencias inválidas."
        ) from exc

    db.refresh(persona)
    return persona


def actualizar_persona(db: Session, persona_id: str, data: PersonaUpdate) -> Personas:
    persona = obtener_persona(db, persona_id)
    cambios = data.model_dump(exclude_unset=True)
    password = cambios.pop("password", None)

    if cambios.get("nombre_usuario") is not None:
        _verificar_usuario_unico(db, cambios["nombre_usuario"], persona_id=persona.id)

    if cambios.get("id_rol") is not None:
        ensure_exists(db, Rol, cambios["id_rol"], "el rol")

    if cambios.get("id_tipo_documento") is not None:
        ensure_exists(
            db, TipoDocumento, cambios["id_tipo_documento"], "el tipo de documento"
        )

    for campo, valor in cambios.items():
        setattr(persona, campo, valor)

    if password is not None:
        persona.contrasena = _hash_como_bytes(password)

    # Seguridad: si cambia la contraseña o la persona deja de estar activa,
    # se cierran todas sus sesiones abiertas.
    if password is not None or not es_estado_activo(persona.estado):
        revoke_user_sessions(db, persona.id)

    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise ConflictError(
            "No se pudo guardar: hay datos duplicados o referencias inválidas."
        ) from exc

    db.refresh(persona)
    return persona


def eliminar_persona(db: Session, persona_id: str, actor_id: str) -> None:
    if persona_id == actor_id:
        raise BusinessRuleError("No puedes eliminar tu propia cuenta.")

    persona = obtener_persona(db, persona_id)

    try:
        db.delete(persona)
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise ConflictError(
            "No se puede eliminar la persona: tiene registros relacionados."
        ) from exc
