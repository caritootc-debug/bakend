"""Rutas de operacion. Operaciones de confección y su precio."""

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_staff, get_current_user
from app.infrastructure.database.session import get_db
from app.models.personas import Personas
from app.schemas.operacion import OperacionCreate, OperacionResponse, OperacionUpdate
from app.services.operacion_service import operacion_service

router = APIRouter(prefix="/operaciones", tags=["Operaciones"])


@router.get("", response_model=list[OperacionResponse])
def listar_operacion(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    id_maquina: int | None = None,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_user),
):
    """Lista registros (paginado y con filtros opcionales)."""

    return operacion_service.listar(db, skip, limit, id_maquina=id_maquina)


@router.post("", response_model=OperacionResponse, status_code=status.HTTP_201_CREATED)
def crear_operacion(
    data: OperacionCreate,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_staff),
):
    """Registra la operación."""

    return operacion_service.crear(db, data)


@router.get("/{operacion_id}", response_model=OperacionResponse)
def obtener_operacion(
    operacion_id: int,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_user),
):
    """Consulta la operación por su identificador."""

    return operacion_service.obtener(db, operacion_id)


@router.put("/{operacion_id}", response_model=OperacionResponse)
def actualizar_operacion(
    operacion_id: int,
    data: OperacionUpdate,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_staff),
):
    """Actualiza los campos enviados de la operación."""

    return operacion_service.actualizar(db, operacion_id, data)


@router.delete("/{operacion_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_operacion(
    operacion_id: int,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_staff),
):
    """Elimina la operación (409 si tiene registros relacionados)."""

    operacion_service.eliminar(db, operacion_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
