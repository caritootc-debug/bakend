"""Servicio de tipo_documento. Catálogo de tipos de documento (RF-06.1)."""

from app.models.tipo_documento import TipoDocumento
from app.services.crud_base import CRUDService


tipo_documento_service = CRUDService(
    model=TipoDocumento,
    nombre="el tipo de documento",
    unique_fields=["id"],
    required_fields=["nombre_tipo"],
)
