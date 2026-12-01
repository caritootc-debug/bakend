"""Rutas de lote_produccion. Lotes de producción."""

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_staff, get_current_user
from app.infrastructure.database.session import get_db
from app.models.personas import Personas
from app.schemas.lote_produccion import LoteProduccionCreate, LoteProduccionResponse, LoteProduccionUpdate
from app.services.lote_produccion_service import lote_produccion_service

router = APIRouter(prefix="/lotes-produccion", tags=["Lotes de producción"])


@router.get("", response_model=list[LoteProduccionResponse])
def listar_lote_produccion(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    estado_lote: str | None = None,
    id_empresa: int | None = None,
    id_referencia: int | None = None,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_user),
):
    """Lista registros (paginado y con filtros opcionales)."""

    return lote_produccion_service.listar(db, skip, limit, estado_lote=estado_lote, id_empresa=id_empresa, id_referencia=id_referencia)


@router.post("", response_model=LoteProduccionResponse, status_code=status.HTTP_201_CREATED)
def crear_lote_produccion(
    data: LoteProduccionCreate,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_staff),
):
    """Registra el lote."""

    return lote_produccion_service.crear(db, data)


@router.get("/{lote_produccion_id}", response_model=LoteProduccionResponse)
def obtener_lote_produccion(
    lote_produccion_id: int,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_user),
):
    """Consulta el lote por su identificador."""

    return lote_produccion_service.obtener(db, lote_produccion_id)


@router.put("/{lote_produccion_id}", response_model=LoteProduccionResponse)
def actualizar_lote_produccion(
    lote_produccion_id: int,
    data: LoteProduccionUpdate,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_staff),
):
    """Actualiza los campos enviados del lote."""

    return lote_produccion_service.actualizar(db, lote_produccion_id, data)


@router.delete("/{lote_produccion_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_lote_produccion(
    lote_produccion_id: int,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_staff),
):
    """Elimina el lote (409 si tiene registros relacionados)."""

    lote_produccion_service.eliminar(db, lote_produccion_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
