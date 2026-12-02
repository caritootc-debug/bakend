"""Servicio de solicitudes de días libres, permisos y vacaciones (E-07, RF-07.2)."""

from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import BusinessRuleError, ConflictError, NotFoundError, PermissionDeniedError
from app.domain.enums.solicitud import EstadoSolicitud
from app.domain.utils.estado_utils import es_estado_activo
from app.models.dias_libres import DiasLibres
from app.models.operario import Operario
from app.schemas.dias_libres import SolicitudCreate


def crear_solicitud(db: Session, operario: Operario, data: SolicitudCreate) -> DiasLibres:
    """RN-03: el empleado registra la solicitud; RN-04: nace en estado Pendiente."""

    if not es_estado_activo(operario.estado):
        raise BusinessRuleError("Tu usuario de operario está inactivo: no puedes crear solicitudes.")

    if data.fecha < date.today():
        raise BusinessRuleError("La fecha de la solicitud no puede ser anterior a hoy.")

    # No se duplican solicitudes vivas (Pendiente o Aprobada) del mismo operario para la misma fecha.
    duplicada = db.scalar(
        select(DiasLibres).where(
            DiasLibres.id_operario == operario.id,
            DiasLibres.fecha == data.fecha,
            DiasLibres.estado.in_([EstadoSolicitud.PENDIENTE.value, EstadoSolicitud.APROBADA.value]),
        )
    )

    if duplicada is not None:
        raise ConflictError(
            f"Ya tienes una solicitud {duplicada.estado.lower()} para esa fecha."
        )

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


def listar_solicitudes_de_operario(
    db: Session, id_operario: int, estado: str | None = None
) -> list[DiasLibres]:
    stmt = select(DiasLibres).where(DiasLibres.id_operario == id_operario)

    if estado is not None:
        stmt = stmt.where(DiasLibres.estado == estado)

    return list(db.scalars(stmt.order_by(DiasLibres.fecha.desc(), DiasLibres.id.desc())))


def cancelar_solicitud_propia(db: Session, operario: Operario, solicitud_id: int) -> None:
    """El empleado retira una solicitud suya mientras siga Pendiente."""

    solicitud = db.get(DiasLibres, solicitud_id)

    # RNF-03: una solicitud ajena se responde como "no encontrada".
    if solicitud is None or solicitud.id_operario != operario.id:
        raise NotFoundError("No se encontró la solicitud solicitada.")

    if solicitud.estado != EstadoSolicitud.PENDIENTE.value:
        raise PermissionDeniedError("Solo puedes cancelar solicitudes que sigan Pendientes.")

    db.delete(solicitud)
    db.commit()


def listar_solicitudes(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    id_operario: int | None = None,
    estado: str | None = None,
    tipo: str | None = None,
    desde: date | None = None,
    hasta: date | None = None,
) -> list[DiasLibres]:
    stmt = select(DiasLibres)

    if tipo is not None:
        stmt = stmt.where(DiasLibres.tipo == tipo)

    if desde is not None:
        stmt = stmt.where(DiasLibres.fecha >= desde)

    if hasta is not None:
        stmt = stmt.where(DiasLibres.fecha <= hasta)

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
