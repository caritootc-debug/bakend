"""Servicio de solicitudes de días libres, permisos y vacaciones (E-07, RF-07.2)."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import BusinessRuleError, ConflictError, NotFoundError
from app.domain.enums.solicitud import EstadoSolicitud
from app.models.dias_libres import DiasLibres
from app.models.operario import Operario
from app.schemas.dias_libres import SolicitudCreate


def crear_solicitud(db: Session, operario: Operario, data: SolicitudCreate) -> DiasLibres:
    """RN-03: el empleado registra la solicitud; RN-04: nace en estado Pendiente."""

    solicitud = DiasLibres(
        id_operario=operario.id,
        tipo=data.tipo.value,
        fecha=data.fecha,
        motivo=data.motivo,
        estado=EstadoSolicitud.PENDIENTE.value,
    )

    db.add(solicitud)
    db.commit()
    db.refresh(solicitud)
    return solicitud


def listar_solicitudes_de_operario(db: Session, id_operario: int) -> list[DiasLibres]:
    stmt = (
        select(DiasLibres)
        .where(DiasLibres.id_operario == id_operario)
        .order_by(DiasLibres.fecha.desc(), DiasLibres.id.desc())
    )
    return list(db.scalars(stmt))


def listar_solicitudes(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    id_operario: int | None = None,
    estado: str | None = None,
) -> list[DiasLibres]:
    stmt = select(DiasLibres)

    if id_operario is not None:
        stmt = stmt.where(DiasLibres.id_operario == id_operario)

    if estado is not None:
        stmt = stmt.where(DiasLibres.estado == estado)

    stmt = stmt.order_by(DiasLibres.fecha.desc(), DiasLibres.id.desc()).offset(skip).limit(limit)
    return list(db.scalars(stmt))


def obtener_solicitud(db: Session, solicitud_id: int) -> DiasLibres:
    solicitud = db.get(DiasLibres, solicitud_id)

    if solicitud is None:
        raise NotFoundError("No se encontró la solicitud solicitada.")

    return solicitud


def resolver_solicitud(
    db: Session,
    solicitud_id: int,
    nuevo_estado: EstadoSolicitud,
) -> DiasLibres:
    """RN-05: solo el administrador aprueba o rechaza (se exige en la ruta)."""

    if nuevo_estado == EstadoSolicitud.PENDIENTE:
        raise BusinessRuleError("La decisión debe ser Aprobada o Rechazada.")

    solicitud = obtener_solicitud(db, solicitud_id)

    if solicitud.estado != EstadoSolicitud.PENDIENTE.value:
        raise ConflictError("La solicitud ya fue resuelta.")

    solicitud.estado = nuevo_estado.value
    db.commit()
    db.refresh(solicitud)
    return solicitud


def eliminar_solicitud(db: Session, solicitud_id: int) -> None:
    solicitud = obtener_solicitud(db, solicitud_id)
    db.delete(solicitud)
    db.commit()
