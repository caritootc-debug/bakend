"""Servicio de horarios (E-07, RF-07.1): administrar y asignar turnos."""

from typing import Any

from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import BusinessRuleError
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


def listar_horarios(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    id_operario: int | None = None,
    dia: str | None = None,
) -> list[Horarios]:
    return horarios_crud.listar(db, skip, limit, id_operario=id_operario, dia=dia)


def listar_horarios_de_operario(db: Session, id_operario: int) -> list[Horarios]:
    """RN-07: cada empleado consulta sus propios horarios."""

    stmt = select(Horarios).where(Horarios.id_operario == id_operario).order_by(Horarios.id)
    return list(db.scalars(stmt))


def obtener_horario(db: Session, horario_id: int) -> Horarios:
    return horarios_crud.obtener(db, horario_id)


def crear_horario(db: Session, data: BaseModel) -> Horarios:
    return horarios_crud.crear(db, _a_columnas(data, solo_enviados=False))


def actualizar_horario(db: Session, horario_id: int, data: BaseModel) -> Horarios:
    return horarios_crud.actualizar(db, horario_id, _a_columnas(data, solo_enviados=True))


def eliminar_horario(db: Session, horario_id: int) -> None:
    horarios_crud.eliminar(db, horario_id)
