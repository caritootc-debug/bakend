"""Servicio de horarios (E-07, RF-07.1): administrar y asignar turnos."""

from typing import Any

from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import BusinessRuleError, ConflictError
from app.domain.utils.estado_utils import es_estado_activo
from app.models.horarios import Horarios
from app.models.operario import Operario
from app.services.crud_base import CRUDService


def _validar_turno(valores: dict[str, Any]) -> None:
    if not valores.get("es_libre"):
        inicio = valores.get("hora_inicio")
        fin = valores.get("hora_fin")

        if inicio is None or fin is None:
            raise BusinessRuleError("Un turno debe tener hora de inicio y de finalización.")

        if fin <= inicio:
            raise BusinessRuleError(
                "La hora de finalización debe ser posterior a la de inicio."
            )


horarios_crud = CRUDService(
    model=Horarios,
    nombre="el horario",
    fk_checks=[("id_operario", Operario, "el operario")],
    extra_validation=_validar_turno,
)


def _a_columnas(data: BaseModel, solo_enviados: bool) -> dict[str, Any]:
    valores = data.model_dump(exclude_unset=solo_enviados)

    # es_libre es TINYINT en la base de datos (0/1).
    if valores.get("es_libre") is not None:
        valores["es_libre"] = int(valores["es_libre"])

    return valores


DIAS_ORDEN = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]


def _orden_dia(horario: Horarios) -> tuple[int, int]:
    dia = horario.dia if horario.dia in DIAS_ORDEN else None
    return (DIAS_ORDEN.index(dia) if dia else len(DIAS_ORDEN), horario.id)


def listar_horarios(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    id_operario: int | None = None,
    dia: str | None = None,
    es_libre: bool | None = None,
) -> list[Horarios]:
    return horarios_crud.listar(
        db,
        skip,
        limit,
        id_operario=id_operario,
        dia=dia,
        es_libre=None if es_libre is None else int(es_libre),
    )


def listar_horarios_de_operario(db: Session, id_operario: int) -> list[Horarios]:
    """RN-07: cada empleado consulta sus propios horarios (ordenados de lunes a domingo)."""

    stmt = select(Horarios).where(Horarios.id_operario == id_operario)
    return sorted(db.scalars(stmt), key=_orden_dia)


def _exigir_dia_unico(
    db: Session, id_operario: int | None, dia: str | None, horario_id: int | None
) -> None:
    """Un operario tiene un solo horario por día de la semana."""

    if id_operario is None or dia is None:
        return

    existente = db.scalar(
        select(Horarios).where(Horarios.id_operario == id_operario, Horarios.dia == dia)
    )

    if existente is not None and existente.id != horario_id:
        raise ConflictError(f"Ese operario ya tiene un horario asignado para el {dia}. Edítalo en su lugar.")


def obtener_horario(db: Session, horario_id: int) -> Horarios:
    return horarios_crud.obtener(db, horario_id)


def crear_horario(db: Session, data: BaseModel) -> Horarios:
    valores = _a_columnas(data, solo_enviados=False)

    operario = db.get(Operario, valores["id_operario"])

    if operario is not None and not es_estado_activo(operario.estado):
        raise BusinessRuleError("El operario está inactivo: no se le puede asignar un horario.")

    _exigir_dia_unico(db, valores["id_operario"], valores["dia"], None)

    # Un día libre no lleva horas.
    if valores.get("es_libre"):
        valores["hora_inicio"] = None
        valores["hora_fin"] = None

    return horarios_crud.crear(db, valores)


def actualizar_horario(db: Session, horario_id: int, data: BaseModel) -> Horarios:
    horario = horarios_crud.obtener(db, horario_id)
    cambios = _a_columnas(data, solo_enviados=True)

    _exigir_dia_unico(db, horario.id_operario, cambios.get("dia"), horario.id)

    if cambios.get("es_libre", horario.es_libre):
        cambios["hora_inicio"] = None
        cambios["hora_fin"] = None

    return horarios_crud.actualizar(db, horario_id, cambios)


def eliminar_horario(db: Session, horario_id: int) -> None:
    horarios_crud.eliminar(db, horario_id)
