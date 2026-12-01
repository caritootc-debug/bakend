"""Servicio de referencia_pantalon. Catálogo de referencias de pantalón."""

from app.models.referencia_pantalon import ReferenciaPantalon
from app.services.crud_base import CRUDService


referencia_pantalon_service = CRUDService(
    model=ReferenciaPantalon,
    nombre="la referencia de pantalón",
    unique_fields=["codigo_referencia"],
    required_fields=["codigo_referencia", "nombre_referencia"],
)
