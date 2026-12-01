"""Servicio de maquina. Máquinas de la planta."""

from app.models.maquina import Maquina
from app.models.modulo import Modulo
from app.services.crud_base import CRUDService


maquina_service = CRUDService(
    model=Maquina,
    nombre="la máquina",
    fk_checks=[
        ("id_modulo", Modulo, "el módulo"),
    ],
    unique_fields=["codigo_maquina"],
    required_fields=["codigo_maquina", "tipo_maquina"],
)
