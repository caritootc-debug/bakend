"""
Servicio de personas (RF-06.1).

La contraseña se recibe en texto solo para convertirla en un hash Argon2id; se
guarda como bytes UTF-8 en `personas.contraseña` y nunca se devuelve.
"""

from sqlalchemy import func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import BusinessRuleError, ConflictError, NotFoundError
from app.core.security import hash_password
from app.domain.enums.rol_nombre import RolNombre
from app.domain.utils.estado_utils import es_estado_activo
from app.models.operario import Operario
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


def _verificar_correo_unico(db: Session, correo: str | None, persona_id: str | None) -> None:
    """El correo identifica a la persona: no puede repetirse (sin distinguir mayúsculas)."""

    if not correo:
        return

    existente = db.scalar(select(Personas).where(func.lower(Personas.correo) == correo.lower()))

    if existente is not None and existente.id != persona_id:
        raise ConflictError("Ese correo ya está registrado en otra persona.")


def _es_admin(db: Session, persona: Personas) -> bool:
    rol = db.get(Rol, persona.id_rol) if persona.id_rol is not None else None
    return rol is not None and (rol.descripcion or "").strip().lower() == RolNombre.ADMINISTRADOR.value.lower()


def _administradores_activos(db: Session, excluyendo: str | None = None) -> int:
    """Cuántos administradores activos hay (opcionalmente sin contar a uno)."""

    stmt = (
        select(func.count())
        .select_from(Personas)
        .join(Rol, Rol.id == Personas.id_rol)
        .where(
            func.lower(Rol.descripcion) == RolNombre.ADMINISTRADOR.value.lower(),
            func.lower(Personas.estado) == "activo",
        )
    )

    if excluyendo is not None:
        stmt = stmt.where(Personas.id != excluyendo)

    return int(db.scalar(stmt) or 0)


def _proteger_ultimo_admin(db: Session, persona: Personas, cambios: dict) -> None:
    """Nunca se puede quedar el sistema sin un administrador activo."""

    if not (_es_admin(db, persona) and es_estado_activo(persona.estado)):
        return

    nuevo_rol = cambios.get("id_rol", persona.id_rol)
    nuevo_estado = cambios.get("estado", persona.estado)

    rol_nuevo = db.get(Rol, nuevo_rol) if nuevo_rol is not None else None
    sigue_admin = rol_nuevo is not None and (
        (rol_nuevo.descripcion or "").strip().lower() == RolNombre.ADMINISTRADOR.value.lower()
    )

    if sigue_admin and es_estado_activo(nuevo_estado):
        return

    if _administradores_activos(db, excluyendo=persona.id) == 0:
        raise BusinessRuleError(
            "No puedes quitar el rol ni desactivar al único administrador activo del sistema."
        )


def listar_personas(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    id_rol: int | None = None,
    estado: str | None = None,
    id_tipo_documento: str | None = None,
    q: str | None = None,
) -> list[Personas]:
    stmt = select(Personas)

    if id_tipo_documento is not None:
        stmt = stmt.where(Personas.id_tipo_documento == id_tipo_documento)

    texto = (q or "").strip().lower()
    if texto:
        patron = f"%{texto}%"
        stmt = stmt.where(
            or_(
                func.lower(Personas.id).like(patron),
                func.lower(Personas.nombres).like(patron),
                func.lower(Personas.apellidos).like(patron),
                func.lower(Personas.nombre_usuario).like(patron),
                func.lower(Personas.correo).like(patron),
            )
        )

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
    _verificar_correo_unico(db, data.correo, persona_id=None)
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

    if cambios.get("correo") is not None:
        _verificar_correo_unico(db, cambios["correo"], persona_id=persona.id)

    if cambios.get("id_rol") is not None:
        ensure_exists(db, Rol, cambios["id_rol"], "el rol")

    # Campos obligatorios: una actualización parcial no puede dejarlos en null.
    for campo in ("nombres", "apellidos", "id_rol", "estado", "nombre_usuario", "id_tipo_documento"):
        if campo in cambios and cambios[campo] is None:
            raise BusinessRuleError(f"El campo '{campo}' no puede quedar vacío.")

    _proteger_ultimo_admin(db, persona, cambios)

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

    if _es_admin(db, persona) and es_estado_activo(persona.estado):
        if _administradores_activos(db, excluyendo=persona.id) == 0:
            raise BusinessRuleError("No puedes eliminar al único administrador activo del sistema.")

    if db.scalar(select(func.count()).select_from(Operario).where(Operario.documento == persona.id)):
        raise ConflictError(
            "No se puede eliminar la persona: está vinculada a un operario. "
            "Desactívala o elimina primero el operario."
        )

    try:
        db.delete(persona)
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise ConflictError(
            "No se puede eliminar la persona: tiene registros relacionados."
        ) from exc
