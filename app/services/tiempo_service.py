"""
Servicio de asistencia (E-01).

Una fila de `tiempo` por operario y día con los cuatro movimientos de la jornada
(RN-03). Registrar la entrada crea la fila; los demás movimientos la actualizan.
La fecha y la hora las toma el sistema (hora local del servidor).
"""

from datetime import date, datetime, time
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import BusinessRuleError, ConflictError, NotFoundError
from app.domain.enums.movimiento_jornada import EstadoJornada, MovimientoJornada
from app.domain.rules.jornada import (
    CAMPOS_ORDEN,
    estado_de_jornada,
    horas_trabajadas,
    siguiente_movimiento,
    validar_secuencia,
)
from app.domain.utils.estado_utils import es_estado_activo
from app.models.operario import Operario
from app.models.tiempo import Tiempo
from app.schemas.tiempo import TiempoCreate, TiempoUpdate


def _validar_orden(registro_completo: dict[str, Any]) -> None:
    """Conserva el nombre del 30 %: ahora valida la jornada completa (secuencia y orden)."""

    validar_secuencia(registro_completo)


def registrar_movimiento(
    db: Session,
    operario: Operario,
    movimiento: MovimientoJornada,
) -> Tiempo:
    """RF-01.1: registra un movimiento de la jornada de hoy para el operario autenticado."""

    ahora = datetime.now()
    hoy: date = ahora.date()
    hora: time = ahora.time().replace(microsecond=0)

    registro = db.scalar(
        select(Tiempo).where(
            Tiempo.id_operario == operario.id,
            Tiempo.fecha == hoy,
        )
    )

    if not es_estado_activo(operario.estado):
        raise BusinessRuleError("Tu usuario de operario está inactivo: no puedes registrar asistencia.")

    if movimiento == MovimientoJornada.ENTRADA:
        if registro is not None:
            raise ConflictError("Ya registraste la entrada de hoy.")

        registro = Tiempo(
            id_operario=operario.id,
            empleado=operario.documento,
            fecha=hoy,
            hora_entrada=hora,
            estado=EstadoJornada.EN_JORNADA.value,
        )
        db.add(registro)
        db.commit()
        db.refresh(registro)
        return registro

    if registro is None or registro.hora_entrada is None:
        raise BusinessRuleError("Primero debes registrar la entrada de hoy.")

    if registro.hora_salida is not None:
        raise ConflictError("Tu jornada de hoy ya finalizó.")

    if movimiento == MovimientoJornada.INICIO_DESCANSO:
        if registro.inicio_descanso is not None:
            raise ConflictError("Ya registraste el inicio del descanso de hoy.")

        registro.inicio_descanso = hora
        registro.estado = EstadoJornada.EN_DESCANSO.value

    elif movimiento == MovimientoJornada.FIN_DESCANSO:
        if registro.inicio_descanso is None:
            raise BusinessRuleError("Primero debes registrar el inicio del descanso.")

        if registro.fin_descanso is not None:
            raise ConflictError("Ya registraste el fin del descanso de hoy.")

        registro.fin_descanso = hora
        registro.estado = EstadoJornada.EN_JORNADA.value

    elif movimiento == MovimientoJornada.SALIDA:
        if registro.inicio_descanso is not None and registro.fin_descanso is None:
            raise BusinessRuleError(
                "Debes registrar el fin del descanso antes de registrar la salida."
            )

        registro.hora_salida = hora
        registro.estado = EstadoJornada.FINALIZADA.value

    # Seguridad adicional: el movimiento nuevo debe quedar después de los anteriores.
    try:
        validar_secuencia({campo: getattr(registro, campo) for campo in CAMPOS_ORDEN})
    except BusinessRuleError:
        db.rollback()
        raise

    db.commit()
    db.refresh(registro)
    return registro


def _consulta(
    id_operario: int | None,
    desde: date | None,
    hasta: date | None,
):
    stmt = select(Tiempo)

    if id_operario is not None:
        stmt = stmt.where(Tiempo.id_operario == id_operario)

    if desde is not None:
        stmt = stmt.where(Tiempo.fecha >= desde)

    if hasta is not None:
        stmt = stmt.where(Tiempo.fecha <= hasta)

    return stmt.order_by(Tiempo.fecha.desc(), Tiempo.id.desc())


def listar_registros(
    db: Session,
    id_operario: int | None = None,
    desde: date | None = None,
    hasta: date | None = None,
    skip: int = 0,
    limit: int = 100,
    estado: str | None = None,
) -> list[Tiempo]:
    """RF-01.2 (con id_operario del usuario autenticado) y RF-01.3 (consulta general)."""

    if desde is not None and hasta is not None and hasta < desde:
        raise BusinessRuleError("La fecha 'hasta' no puede ser anterior a 'desde'.")

    stmt = _consulta(id_operario, desde, hasta)

    if estado is not None:
        stmt = stmt.where(Tiempo.estado == estado)

    return list(db.scalars(stmt.offset(skip).limit(limit)))


def jornada_de_hoy(db: Session, operario: Operario) -> dict[str, Any]:
    """Jornada de hoy del operario y los movimientos que puede registrar ahora."""

    hoy = datetime.now().date()
    registro = db.scalar(
        select(Tiempo).where(Tiempo.id_operario == operario.id, Tiempo.fecha == hoy)
    )
    columnas = (
        {campo: getattr(registro, campo) for campo in CAMPOS_ORDEN} if registro is not None else None
    )
    return {
        "fecha": hoy,
        "registro": registro,
        "movimientos_disponibles": siguiente_movimiento(columnas),
    }


def resumen_asistencia(
    db: Session,
    id_operario: int,
    desde: date | None = None,
    hasta: date | None = None,
) -> dict[str, Any]:
    """Jornadas y horas efectivas de un operario en un periodo."""

    if db.get(Operario, id_operario) is None:
        raise NotFoundError("No se encontró el operario solicitado.")

    registros = listar_registros(db, id_operario, desde, hasta, skip=0, limit=100000)
    horas = [
        horas_trabajadas({campo: getattr(r, campo) for campo in CAMPOS_ORDEN}) for r in registros
    ]
    completas = [h for h in horas if h is not None]

    return {
        "id_operario": id_operario,
        "desde": desde,
        "hasta": hasta,
        "jornadas": len(registros),
        "jornadas_completas": len(completas),
        "horas_trabajadas": round(sum(completas), 2),
    }


def crear_registro_manual(db: Session, data: TiempoCreate) -> Tiempo:
    """RF-01.3: la administración registra una jornada completa o parcial de un día."""

    operario = db.get(Operario, data.id_operario)

    if operario is None:
        raise BusinessRuleError("No existe el operario indicado.")

    if data.fecha > datetime.now().date():
        raise BusinessRuleError("No se puede registrar asistencia de una fecha futura.")

    existente = db.scalar(
        select(Tiempo).where(Tiempo.id_operario == data.id_operario, Tiempo.fecha == data.fecha)
    )

    if existente is not None:
        raise ConflictError("Ese operario ya tiene un registro de asistencia en esa fecha. Edítalo en su lugar.")

    movimientos = {campo: getattr(data, campo) for campo in CAMPOS_ORDEN}
    validar_secuencia(movimientos)

    registro = Tiempo(
        id_operario=operario.id,
        empleado=operario.documento,
        fecha=data.fecha,
        estado=estado_de_jornada(movimientos),
        **movimientos,
    )
    db.add(registro)
    db.commit()
    db.refresh(registro)
    return registro


def obtener_registro(db: Session, registro_id: int) -> Tiempo:
    registro = db.get(Tiempo, registro_id)

    if registro is None:
        raise NotFoundError("No se encontró el registro de asistencia solicitado.")

    return registro


def actualizar_registro(db: Session, registro_id: int, data: TiempoUpdate) -> Tiempo:
    """RF-01.3: la administración corrige un registro de asistencia."""

    registro = obtener_registro(db, registro_id)
    cambios = data.model_dump(exclude_unset=True)
    cambios.pop("estado", None)  # el estado siempre se deriva de los movimientos

    completo = {
        "hora_entrada": registro.hora_entrada,
        "inicio_descanso": registro.inicio_descanso,
        "fin_descanso": registro.fin_descanso,
        "hora_salida": registro.hora_salida,
        **cambios,
    }
    _validar_orden(completo)

    for campo, valor in cambios.items():
        setattr(registro, campo, valor)

    nuevo_estado = estado_de_jornada(completo)
    if nuevo_estado is not None:
        registro.estado = nuevo_estado

    db.commit()
    db.refresh(registro)
    return registro


def eliminar_registro(db: Session, registro_id: int) -> None:
    registro = obtener_registro(db, registro_id)
    db.delete(registro)
    db.commit()
