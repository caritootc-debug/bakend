"""Servicio de empresa_contratante. Catálogo de empresas contratantes."""

from app.models.empresa_contratante import EmpresaContratante
from app.services.crud_base import CRUDService


empresa_contratante_service = CRUDService(
    model=EmpresaContratante,
    nombre="la empresa contratante",
    unique_fields=["nit"],
    required_fields=["nombre_empresa", "nit"],
)
