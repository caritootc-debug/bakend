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
from app.models.operario import Operario
from app.models.tiempo import Tiempo
from app.schemas.tiempo import TiempoUpdate


def _validar_orden(registro_completo: dict[str, Any]) -> None:
    """Los movimientos presentes deben estar en orden cronológico."""

    orden = ["hora_entrada", "inicio_descanso", "fin_descanso", "hora_salida"]
    anterior: time | None = None

    for campo in orden:
        valor = registro_completo.get(campo)

        if valor is None:
            continue

        if anterior is not None and valor < anterior:
            raise BusinessRuleError(
                "Las horas de la jornada deben estar en orden: entrada, "
                "inicio de descanso, fin de descanso y salida."
            )

        anterior = valor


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
) -> list[Tiempo]:
    """RF-01.2 (con id_operario del usuario autenticado) y RF-01.3 (consulta general)."""

    stmt = _consulta(id_operario, desde, hasta).offset(skip).limit(limit)
    return list(db.scalars(stmt))


def obtener_registro(db: Session, registro_id: int) -> Tiempo:
    registro = db.get(Tiempo, registro_id)

    if registro is None:
        raise NotFoundError("No se encontró el registro de asistencia solicitado.")

    return registro


def actualizar_registro(db: Session, registro_id: int, data: TiempoUpdate) -> Tiempo:
    """RF-01.3: la administración corrige un registro de asistencia."""

    registro = obtener_registro(db, registro_id)
    cambios = data.model_dump(exclude_unset=True)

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

    db.commit()
    db.refresh(registro)
    return registro


def eliminar_registro(db: Session, registro_id: int) -> None:
    registro = obtener_registro(db, registro_id)
    db.delete(registro)
    db.commit()
