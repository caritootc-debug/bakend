"""Servicio de lote_produccion. Lotes de producción."""

from typing import Any

from app.core.exceptions import BusinessRuleError
from app.models.empresa_contratante import EmpresaContratante
from app.models.lote_produccion import LoteProduccion
from app.models.personas import Personas
from app.models.referencia_pantalon import ReferenciaPantalon
from app.services.crud_base import CRUDService


def _validar_fechas(valores: dict[str, Any]) -> None:
    fecha_recepcion = valores.get("fecha_recepcion")
    fecha_entrega = valores.get("fecha_entrega")
    if fecha_recepcion is not None and fecha_entrega is not None and fecha_entrega < fecha_recepcion:
        raise BusinessRuleError("La fecha de entrega no puede ser anterior a la de recepción.")


lote_produccion_service = CRUDService(
    model=LoteProduccion,
    nombre="el lote",
    fk_checks=[
        ("id_referencia", ReferenciaPantalon, "la referencia de pantalón"),
        ("id_empresa", EmpresaContratante, "la empresa contratante"),
        ("id_supervisor", Personas, "la persona"),
    ],
    required_fields=["fecha_recepcion", "cantidad_prendas", "id_referencia", "id_empresa"],
    extra_validation=_validar_fechas,
)
