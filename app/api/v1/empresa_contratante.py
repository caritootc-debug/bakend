"""Rutas de empresa_contratante. Catálogo de empresas contratantes."""

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_staff, get_current_user
from app.infrastructure.database.session import get_db
from app.models.personas import Personas
from app.schemas.empresa_contratante import EmpresaContratanteCreate, EmpresaContratanteResponse, EmpresaContratanteUpdate
from app.services.empresa_contratante_service import empresa_contratante_service

router = APIRouter(prefix="/empresas-contratantes", tags=["Empresas contratantes"])


@router.get("", response_model=list[EmpresaContratanteResponse])
def listar_empresa_contratante(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_user),
):
    """Lista registros (paginado)."""

    return empresa_contratante_service.listar(db, skip, limit)


@router.post("", response_model=EmpresaContratanteResponse, status_code=status.HTTP_201_CREATED)
def crear_empresa_contratante(
    data: EmpresaContratanteCreate,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_staff),
):
    """Registra la empresa contratante."""

    return empresa_contratante_service.crear(db, data)


@router.get("/{empresa_contratante_id}", response_model=EmpresaContratanteResponse)
def obtener_empresa_contratante(
    empresa_contratante_id: int,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_user),
):
    """Consulta la empresa contratante por su identificador."""

    return empresa_contratante_service.obtener(db, empresa_contratante_id)


@router.put("/{empresa_contratante_id}", response_model=EmpresaContratanteResponse)
def actualizar_empresa_contratante(
    empresa_contratante_id: int,
    data: EmpresaContratanteUpdate,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_staff),
):
    """Actualiza los campos enviados de la empresa contratante."""

    return empresa_contratante_service.actualizar(db, empresa_contratante_id, data)


@router.delete("/{empresa_contratante_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_empresa_contratante(
    empresa_contratante_id: int,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_staff),
):
    """Elimina la empresa contratante (409 si tiene registros relacionados)."""

    empresa_contratante_service.eliminar(db, empresa_contratante_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
