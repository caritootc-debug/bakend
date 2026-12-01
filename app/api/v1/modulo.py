"""Rutas de modulo. Módulos de la planta."""

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_staff, get_current_user
from app.infrastructure.database.session import get_db
from app.models.personas import Personas
from app.schemas.modulo import ModuloCreate, ModuloResponse, ModuloUpdate
from app.services.modulo_service import modulo_service

router = APIRouter(prefix="/modulos", tags=["Módulos de planta"])


@router.get("", response_model=list[ModuloResponse])
def listar_modulo(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    id_supervisor: str | None = None,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_user),
):
    """Lista registros (paginado y con filtros opcionales)."""

    return modulo_service.listar(db, skip, limit, id_supervisor=id_supervisor)


@router.post("", response_model=ModuloResponse, status_code=status.HTTP_201_CREATED)
def crear_modulo(
    data: ModuloCreate,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_staff),
):
    """Registra el módulo."""

    return modulo_service.crear(db, data)


@router.get("/{modulo_id}", response_model=ModuloResponse)
def obtener_modulo(
    modulo_id: int,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_user),
):
    """Consulta el módulo por su identificador."""

    return modulo_service.obtener(db, modulo_id)


@router.put("/{modulo_id}", response_model=ModuloResponse)
def actualizar_modulo(
    modulo_id: int,
    data: ModuloUpdate,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_staff),
):
    """Actualiza los campos enviados del módulo."""

    return modulo_service.actualizar(db, modulo_id, data)


@router.delete("/{modulo_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_modulo(
    modulo_id: int,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_staff),
):
    """Elimina el módulo (409 si tiene registros relacionados)."""

    modulo_service.eliminar(db, modulo_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
