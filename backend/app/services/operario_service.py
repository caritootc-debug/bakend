"""Servicio de operario. RF-06.3 Operarios y su asociación con la persona (documento)."""

from datetime import date
from typing import Any

from sqlalchemy.orm import Session

from app.core.exceptions import BusinessRuleError
from app.models.dias_libres import DiasLibres
from app.models.horarios import Horarios
from app.models.operario import Operario
from app.models.pagos import Pagos
from app.models.personas import Personas
from app.models.produccion import Produccion
from app.models.tareas import Tareas
from app.models.tiempo import Tiempo
from app.services.crud_base import CRUDService


def _validar_operario(valores: dict[str, Any]) -> None:
    ingreso = valores.get("fecha_ingreso")

    if ingreso is not None and ingreso > date.today():
        raise BusinessRuleError("La fecha de ingreso no puede ser futura.")


operario_service = CRUDService(
    model=Operario,
    nombre="el operario",
    unique_fields=["documento"],
    required_fields=["nombres", "apellidos", "documento", "fecha_ingreso"],
    extra_validation=_validar_operario,
    dependents=[
        (Tiempo, "id_operario", "registros de asistencia"),
        (Produccion, "id_operario", "registros de producción"),
        (Tareas, "id_operario", "tareas"),
        (Horarios, "id_operario", "horarios"),
        (DiasLibres, "id_operario", "solicitudes de días libres"),
        (Pagos, "id_operario", "pagos"),
    ],
    search_fields=["nombres", "apellidos", "documento"],
)


def _verificar_persona(db: Session, documento: str | None) -> None:
    """Coherencia con el DER: operario.documento debe ser el id de una persona existente."""

    if documento is not None and db.get(Personas, documento) is None:
        raise BusinessRuleError(
            "No existe una persona con ese documento. Registra primero a la persona "
            "(Personas) y luego crea su operario con el mismo documento."
        )


def crear_operario(db: Session, data):
    _verificar_persona(db, data.documento)
    return operario_service.crear(db, data)


def actualizar_operario(db: Session, operario_id: int, data):
    cambios = data.model_dump(exclude_unset=True)
    _verificar_persona(db, cambios.get("documento"))
    return operario_service.actualizar(db, operario_id, data)
