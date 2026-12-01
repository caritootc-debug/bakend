"""Servicio de produccion. RF-04.1 Registrar y administrar producción."""

from typing import Any

from app.core.exceptions import BusinessRuleError
from app.models.lote_produccion import LoteProduccion
from app.models.operacion import Operacion
from app.models.operario import Operario
from app.models.produccion import Produccion
from app.services.crud_base import CRUDService


def _validar_fechas(valores: dict[str, Any]) -> None:
    fecha_inicio = valores.get("fecha_inicio")
    fecha_fin = valores.get("fecha_fin")
    if fecha_inicio is not None and fecha_fin is not None and fecha_fin < fecha_inicio:
        raise BusinessRuleError("La fecha de fin no puede ser anterior a la de inicio.")


produccion_service = CRUDService(
    model=Produccion,
    nombre="el registro de producción",
    fk_checks=[
        ("id_lote", LoteProduccion, "el lote"),
        ("id_operario", Operario, "el operario"),
        ("id_operacion", Operacion, "la operación"),
    ],
    required_fields=["id_operario", "id_operacion", "id_lote", "fecha_inicio", "cantidad_realizada"],
    extra_validation=_validar_fechas,
)
