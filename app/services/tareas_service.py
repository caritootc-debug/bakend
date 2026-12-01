"""Servicio de tareas (E-03)."""

from datetime import date
from typing import Any

from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.exceptions import BusinessRuleError, NotFoundError
from app.domain.enums.estado_tarea import EstadoTarea
from app.models.lote_produccion import LoteProduccion
from app.models.operacion import Operacion
from app.models.operario import Operario
from app.models.produccion import Produccion
from app.models.tareas import Tareas
from app.services.crud_base import CRUDService


def _validar_fechas(valores: dict[str, Any]) -> None:
    asignacion = valores.get("fecha_asignacion")
    limite = valores.get("fecha_limite")

    if asignacion is not None and limite is not None and limite < asignacion:
        raise BusinessRuleError(
            "La fecha límite no puede ser anterior a la fecha de asignación."
        )


tareas_crud = CRUDService(
    model=Tareas,
    nombre="la tarea",
    fk_checks=[
        ("id_operario", Operario, "el operario"),
        ("id_operacion", Operacion, "la operación"),
        ("id_lote", LoteProduccion, "el lote"),
        ("id_produccion", Produccion, "la producción"),
    ],
    required_fields=["id_operario", "titulo"],
    extra_validation=_validar_fechas,
)


def listar_tareas(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    id_operario: int | None = None,
    estado: str | None = None,
    id_lote: int | None = None,
) -> list[Tareas]:
    """RF-03.1 (administración) y RF-03.2 (con id_operario del usuario autenticado)."""

    return tareas_crud.listar(
        db, skip, limit, id_operario=id_operario, estado=estado, id_lote=id_lote
    )


def obtener_tarea(db: Session, tarea_id: int) -> Tareas:
    return tareas_crud.obtener(db, tarea_id)


def crear_tarea(db: Session, data: BaseModel) -> Tareas:
    valores = data.model_dump()

    # RN-06: se conservan las fechas; si no se indica, se asigna hoy.
    if valores.get("fecha_asignacion") is None:
        valores["fecha_asignacion"] = date.today()

    return tareas_crud.crear(db, valores)


def actualizar_tarea(db: Session, tarea_id: int, data: BaseModel) -> Tareas:
    return tareas_crud.actualizar(db, tarea_id, data)


def eliminar_tarea(db: Session, tarea_id: int) -> None:
    tareas_crud.eliminar(db, tarea_id)


def cambiar_estado(
    db: Session,
    tarea_id: int,
    estado: str,
    operario: Operario | None,
) -> Tareas:
    """
    RF-03.3: cambia el estado de una tarea.

    Si `operario` no es None (empleado), la tarea debe estar asignada a él (RN-05);
    si no existe o es de otro operario, se responde "no encontrada". La
    administración (operario=None) puede cambiar cualquier tarea.
    """

    tarea = db.get(Tareas, tarea_id)

    if tarea is None or (operario is not None and tarea.id_operario != operario.id):
        raise NotFoundError("No se encontró la tarea solicitada.")

    hoy = date.today()

    tarea.estado = estado

    # RN-06: se conservan las fechas de inicio y finalización.
    if estado == EstadoTarea.EN_PROCESO.value and tarea.fecha_inicio is None:
        tarea.fecha_inicio = hoy

    if estado == EstadoTarea.FINALIZADA.value:
        if tarea.fecha_inicio is None:
            tarea.fecha_inicio = hoy
        tarea.fecha_finalizacion = hoy
    else:
        tarea.fecha_finalizacion = None

    db.commit()
    db.refresh(tarea)
    return tarea
