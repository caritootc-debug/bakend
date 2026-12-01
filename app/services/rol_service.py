"""Servicio de rol. RF-06.2 Gestionar roles."""

from app.models.rol import Rol
from app.services.crud_base import CRUDService


rol_service = CRUDService(
    model=Rol,
    nombre="el rol",
    unique_fields=["descripcion"],
    required_fields=["descripcion"],
)
