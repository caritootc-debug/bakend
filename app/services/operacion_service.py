"""Servicio de operacion. Operaciones de confección y su precio."""

from app.models.maquina import Maquina
from app.models.operacion import Operacion
from app.services.crud_base import CRUDService


operacion_service = CRUDService(
    model=Operacion,
    nombre="la operación",
    fk_checks=[
        ("id_maquina", Maquina, "la máquina"),
    ],
    required_fields=["nombre_operacion", "precio"],
)
