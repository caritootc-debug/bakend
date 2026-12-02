"""Servicio de tipo_documento. Catálogo de tipos de documento (RF-06.1)."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError
from app.models.personas import Personas
from app.models.tipo_documento import TipoDocumento
from app.services.crud_base import CRUDService


tipo_documento_service = CRUDService(
    model=TipoDocumento,
    nombre="el tipo de documento",
    unique_fields=["id"],
    required_fields=["nombre_tipo"],
    dependents=[(Personas, "id_tipo_documento", "personas")],
    search_fields=["id", "nombre_tipo"],
)


def crear_tipo_documento(db: Session, data):
    """El id (p. ej. CC, TI) se compara sin distinguir mayúsculas y se guarda en mayúsculas."""

    valores = data.model_dump()
    valores["id"] = valores["id"].strip().upper()

    if db.scalar(select(TipoDocumento).where(TipoDocumento.id == valores["id"])) is not None:
        raise ConflictError("Ya existe un tipo de documento con ese código.")

    return tipo_documento_service.crear(db, valores)
