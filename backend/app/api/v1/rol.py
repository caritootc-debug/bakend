"""Rutas de rol. RF-06.2 Gestionar roles."""

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_admin, get_current_staff
from app.infrastructure.database.session import get_db
from app.models.personas import Personas
from app.schemas.rol import RolCreate, RolResponse, RolUpdate
from app.services import rol_service as rol_srv
from app.services.rol_service import rol_service

router = APIRouter(prefix="/roles", tags=["Roles (RF-06.2)"])


@router.get("", response_model=list[RolResponse])
def listar_rol(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    q: str | None = Query(None, max_length=100, description="Texto a buscar en la descripción."),
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_staff),
):
    """Lista roles (paginado, con búsqueda por texto)."""

    return rol_service.listar(db, skip, limit, q=q)


@router.post("", response_model=RolResponse, status_code=status.HTTP_201_CREATED)
def crear_rol(
    data: RolCreate,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_admin),
):
    """Registra el rol."""

    return rol_service.crear(db, data)


@router.get("/{rol_id}", response_model=RolResponse)
def obtener_rol(
    rol_id: int,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_staff),
):
    """Consulta el rol por su identificador."""

    return rol_service.obtener(db, rol_id)


@router.put("/{rol_id}", response_model=RolResponse)
def actualizar_rol(
    rol_id: int,
    data: RolUpdate,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_admin),
):
    """Actualiza los campos enviados del rol."""

    return rol_srv.actualizar_rol(db, rol_id, data)


@router.delete("/{rol_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_rol(
    rol_id: int,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_admin),
):
    """Elimina el rol (422 si es del sistema; 409 si hay personas con ese rol)."""

    rol_srv.eliminar_rol(db, rol_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
