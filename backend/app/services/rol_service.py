"""Servicio de rol. RF-06.2 Gestionar roles."""

from sqlalchemy.orm import Session

from app.core.exceptions import BusinessRuleError
from app.domain.enums.rol_nombre import RolNombre
from app.models.personas import Personas
from app.models.rol import Rol
from app.services.crud_base import CRUDService

# Roles que la lógica de seguridad del sistema reconoce por nombre: no se renombran ni se borran.
ROLES_DEL_SISTEMA = {rol.value.lower() for rol in RolNombre}


def es_rol_del_sistema(descripcion: str | None) -> bool:
    return (descripcion or "").strip().lower() in ROLES_DEL_SISTEMA


rol_service = CRUDService(
    model=Rol,
    nombre="el rol",
    unique_fields=["descripcion"],
    required_fields=["descripcion"],
    dependents=[(Personas, "id_rol", "personas")],
    search_fields=["descripcion"],
)


def actualizar_rol(db: Session, rol_id: int, data):
    rol = rol_service.obtener(db, rol_id)
    cambios = data.model_dump(exclude_unset=True) if hasattr(data, "model_dump") else dict(data)
    nueva = cambios.get("descripcion")

    if (
        es_rol_del_sistema(rol.descripcion)
        and nueva is not None
        and nueva.strip().lower() != (rol.descripcion or "").strip().lower()
    ):
        raise BusinessRuleError(
            f"El rol '{rol.descripcion}' es del sistema y no se puede renombrar."
        )

    return rol_service.actualizar(db, rol_id, data)


def eliminar_rol(db: Session, rol_id: int) -> None:
    rol = rol_service.obtener(db, rol_id)

    if es_rol_del_sistema(rol.descripcion):
        raise BusinessRuleError(
            f"El rol '{rol.descripcion}' es del sistema y no se puede eliminar."
        )

    rol_service.eliminar(db, rol_id)
