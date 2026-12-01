"""Servicio de modulo. Módulos de la planta."""

from app.models.modulo import Modulo
from app.models.personas import Personas
from app.services.crud_base import CRUDService


modulo_service = CRUDService(
    model=Modulo,
    nombre="el módulo",
    fk_checks=[
        ("id_supervisor", Personas, "la persona"),
    ],
    required_fields=["nombre_modulo"],
)
