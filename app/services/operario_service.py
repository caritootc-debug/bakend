"""Servicio de operario. RF-06.3 Operarios y su asociación con la persona (documento)."""

from app.models.operario import Operario
from app.services.crud_base import CRUDService


operario_service = CRUDService(
    model=Operario,
    nombre="el operario",
    unique_fields=["documento"],
    required_fields=["nombres", "apellidos", "documento", "fecha_ingreso"],
)
