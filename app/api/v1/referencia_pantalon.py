"""Rutas de referencia_pantalon. Catálogo de referencias de pantalón."""

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_staff, get_current_user
from app.infrastructure.database.session import get_db
from app.models.personas import Personas
from app.schemas.referencia_pantalon import ReferenciaPantalonCreate, ReferenciaPantalonResponse, ReferenciaPantalonUpdate
from app.services.referencia_pantalon_service import referencia_pantalon_service

router = APIRouter(prefix="/referencias-pantalon", tags=["Referencias de pantalón"])


@router.get("", response_model=list[ReferenciaPantalonResponse])
def listar_referencia_pantalon(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_user),
):
    """Lista registros (paginado)."""

    return referencia_pantalon_service.listar(db, skip, limit)


@router.post("", response_model=ReferenciaPantalonResponse, status_code=status.HTTP_201_CREATED)
def crear_referencia_pantalon(
    data: ReferenciaPantalonCreate,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_staff),
):
    """Registra la referencia de pantalón."""

    return referencia_pantalon_service.crear(db, data)


@router.get("/{referencia_pantalon_id}", response_model=ReferenciaPantalonResponse)
def obtener_referencia_pantalon(
    referencia_pantalon_id: int,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_user),
):
    """Consulta la referencia de pantalón por su identificador."""

    return referencia_pantalon_service.obtener(db, referencia_pantalon_id)


@router.put("/{referencia_pantalon_id}", response_model=ReferenciaPantalonResponse)
def actualizar_referencia_pantalon(
    referencia_pantalon_id: int,
    data: ReferenciaPantalonUpdate,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_staff),
):
    """Actualiza los campos enviados de la referencia de pantalón."""

    return referencia_pantalon_service.actualizar(db, referencia_pantalon_id, data)


@router.delete("/{referencia_pantalon_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_referencia_pantalon(
    referencia_pantalon_id: int,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_staff),
):
    """Elimina la referencia de pantalón (409 si tiene registros relacionados)."""

    referencia_pantalon_service.eliminar(db, referencia_pantalon_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
